#!/usr/bin/env python3

import argparse
import logging
import os
import re
import sys
from typing import Dict, Optional

import ollama

from langchain.chains.summarize import load_summarize_chain
from langchain.prompts import PromptTemplate
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.callbacks.base import BaseCallbackHandler
from langchain_community.document_loaders import TextLoader
from langchain_community.llms import Ollama


class PrintProgressCallback(BaseCallbackHandler):
    """Callback handler for logging progress during summarization."""

    def __init__(self):
        super().__init__()
        self.logger = logging.getLogger(__name__)

    def on_chain_start(self, serialized, inputs, **kwargs):
        self.logger.info("Starting summarization chain...")

    def on_chain_end(self, outputs, **kwargs):
        self.logger.info("Summarization complete.")

    def on_llm_start(self, serialized, prompts, **kwargs):
        self.logger.info(f"Processing {len(prompts)} chunk(s)...")

    def on_llm_end(self, response, **kwargs):
        self.logger.debug("Chunk processed.")

    def on_llm_error(self, error, **kwargs):
        self.logger.error(f"Error encountered: {error}")


def setup_logging(verbose: bool = False):
    """
    Configure logging for the application.

    Args:
        verbose: If True, set log level to INFO; otherwise WARNING
    """
    log_level = logging.INFO if verbose else logging.WARNING
    logging.basicConfig(
        level=log_level,
        format='%(levelname)s: %(message)s',
        stream=sys.stderr
    )


def validate_instruction_input(instruction: str, instruction_type: str = "instruction") -> str:
    """
    Validate user-provided instructions to prevent prompt injection attacks.

    Args:
        instruction: The instruction text to validate
        instruction_type: Description of the instruction type for error messages

    Returns:
        str: The validated instruction

    Raises:
        ValueError: If the instruction contains suspicious patterns
    """
    if not instruction or not instruction.strip():
        raise ValueError(f"error: {instruction_type} cannot be empty")

    # Check for suspicious patterns that might indicate prompt injection
    suspicious_patterns = [
        r'\{\{.*\}\}',  # Template variables that might break LangChain templates
        r'\{%.*%\}',    # Jinja-style template variables
    ]

    for pattern in suspicious_patterns:
        if re.search(pattern, instruction):
            raise ValueError(
                f"error: {instruction_type} contains potentially unsafe template syntax. "
                f"Please remove template variables like {{{{...}}}} from your instructions."
            )

    # Limit instruction length to prevent extremely long inputs
    max_length = 10000
    if len(instruction) > max_length:
        raise ValueError(
            f"error: {instruction_type} exceeds maximum length of {max_length} characters"
        )

    return instruction.strip()


parser = argparse.ArgumentParser(
    prog='summarizer',
    description='summarize a text document with ollama according to instructions')

parser.add_argument('filename', type=str, help='text document to be summarized.')
parser.add_argument('-i', '--initial-instructions', type=str,
                     help="instructions to ollama on how the document should initially be summarized (during the init/map step).")
parser.add_argument('-I', '--initial-instructions-file', type=str,
                    help="file containing instructions on how the document should initially be summarized (during the init/map step).")
parser.add_argument('-s', '--merge-instructions', type=str,
                    help="instructions on how the enhance or integration step should combine documents (during the refine/reduce step).")
parser.add_argument('-S', '--merge-instructions-file', type=str,
                    help="file containing instructions on how the enhance or integration step should combine documents (during the refine/reduce step).")
parser.add_argument('-m', '--model', type=str, help='model to use by ollama.')
parser.add_argument('-c', '--chunk-size', type=int,
                     help='size of chunks to break text into for summary.', default=1900)
parser.add_argument('-o', '--overlap', type=int,
                     help='size of overlap between chunks, to provide shared context.',
                     default=256)
parser.add_argument('-t', '--summary-type',
                     choices=['map_reduce', 'refine'],
                     help='what approach to use when summarizing: map_reduce (parallel) or refine (sequential).',
                     default='map_reduce')
parser.add_argument('-u', '--server', type=str,
                     help='URL of the ollama server.')
parser.add_argument('-n', '--num-ctx', type=int,
                     help='context window size for the LLM (default: 2048).',
                     default=2048)
parser.add_argument('-v', '--verbose', action='store_true', help='provide verbose output.')


def read_file_contents(filename: str) -> str:
    """
    Read file contents with proper error handling.

    Args:
        filename: Path to the file to read

    Returns:
        str: The file contents

    Raises:
        FileNotFoundError: If the file doesn't exist
        PermissionError: If the file can't be read due to permissions
        IOError: For other file reading errors
    """
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        if not content or not content.strip():
            raise ValueError(f"error: file '{filename}' is empty")
        return content
    except FileNotFoundError:
        raise FileNotFoundError(f"error: file '{filename}' not found")
    except PermissionError:
        raise PermissionError(f"error: permission denied reading file '{filename}'")
    except UnicodeDecodeError:
        raise ValueError(f"error: file '{filename}' is not a valid text file (encoding issue)")
    except Exception as e:
        raise IOError(f"error: failed to read file '{filename}': {str(e)}")


def main() -> None:
    args = parser.parse_args()

    # Setup logging based on verbosity
    setup_logging(args.verbose)
    logger = logging.getLogger(__name__)

    if not os.path.isfile(args.filename):
        logger.error(f"the file '{args.filename}' does not exist.")
        sys.exit(1)

    ollama_server = args.server

    if ollama_server is None:
        if os.getenv('OLLAMA_HOST') is None:
            logger.error("server must be specified.")
            sys.exit(2)
        ollama_server = os.getenv('OLLAMA_HOST')

    ollama_model = args.model

    if ollama_model is None:
        if os.getenv('OLLAMA_MODEL') is None:
            try:
                ollama_client = ollama.Client(host=ollama_server)
                models = ollama_client.list()
                model_names = [model['name'] for model in models['models']]
                if not model_names:
                    logger.error(f"no models available on Ollama server at {ollama_server}")
                    sys.exit(2)
                model_str = ", ".join(model_names)
                logger.error(f"pick a model from one of the following options: {model_str}")
                sys.exit(2)
            except Exception as e:
                logger.error(f"failed to connect to Ollama server at {ollama_server}: {str(e)}")
                sys.exit(2)
        ollama_model = os.getenv('OLLAMA_MODEL')

    # Load and validate initial instructions
    init_step = None
    try:
        if args.initial_instructions is not None:
            init_step = args.initial_instructions
        elif args.initial_instructions_file is not None:
            init_step = read_file_contents(args.initial_instructions_file)
        else:
            logger.error("no instructions provided, use -i or -I")
            sys.exit(2)

        init_step = validate_instruction_input(init_step, "initial instructions")
    except (FileNotFoundError, PermissionError, ValueError, IOError) as e:
        logger.error(str(e))
        sys.exit(1)

    # Load and validate merge instructions
    merge_step = None
    try:
        if args.merge_instructions is not None:
            merge_step = args.merge_instructions
        elif args.merge_instructions_file is not None:
            merge_step = read_file_contents(args.merge_instructions_file)
        else:
            merge_step = init_step

        merge_step = validate_instruction_input(merge_step, "merge instructions")
    except (FileNotFoundError, PermissionError, ValueError, IOError) as e:
        logger.error(str(e))
        sys.exit(1)

    # Load and split document
    try:
        loader = TextLoader(args.filename, encoding='utf-8')
        docs = loader.load()

        if not docs or len(docs) == 0:
            logger.error(f"no content loaded from file '{args.filename}'")
            sys.exit(1)

        # Check if document is empty
        total_content = ''.join([doc.page_content for doc in docs])
        if not total_content.strip():
            logger.error(f"file '{args.filename}' contains no text content")
            sys.exit(1)

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=args.chunk_size,
            chunk_overlap=args.overlap)

        split_docs = text_splitter.split_documents(docs)

        if not split_docs or len(split_docs) == 0:
            logger.error("failed to split document into chunks")
            sys.exit(1)

        logger.info(f"document split into {len(split_docs)} chunks for summarization")
    except Exception as e:
        logger.error(f"failed to load or process document '{args.filename}': {str(e)}")
        sys.exit(1)

    # Initialize LLM
    try:
        llm = Ollama(model=ollama_model, base_url=ollama_server, num_ctx=args.num_ctx)
        logger.info(f"initialized Ollama with model '{ollama_model}' (context window: {args.num_ctx})")
    except Exception as e:
        logger.error(f"failed to initialize Ollama LLM with model '{ollama_model}': {str(e)}")
        sys.exit(2)

    summarization_chain = None

    if args.summary_type == 'map_reduce':
        map_prompt = PromptTemplate.from_template(f"""
Summarize text according to these instructions: {init_step}

The text to be summarized is:

{{text}}
""")

        reduce_prompt = PromptTemplate.from_template(f"""
Combine the following summaries according to the instructions: {merge_step}

The summaries to be combined are:
{{text}}
""")

        summarization_chain = load_summarize_chain(
            llm,
            chain_type=args.summary_type,
            map_prompt=map_prompt,
            combine_prompt=reduce_prompt)

    elif args.summary_type == 'refine':
        question_prompt = PromptTemplate.from_template(f"""
Summarize the following text according to these instructions: {init_step}

The text to be summarized is:

{{text}}
""")

        refine_prompt = PromptTemplate.from_template(f"""
We have a partial summary of a document. We need to update that summary with subsequent information.

The current summary is as follows:

{{existing_answer}}

The new information to be integrated is as follows:

{{text}}

Integrate this new information into the existing summary according to the following instructions: {merge_step}
""")

        summarization_chain = load_summarize_chain(
            llm,
            chain_type=args.summary_type,
            question_prompt=question_prompt,
            refine_prompt=refine_prompt)

    logger.info(f"starting summarization with strategy: {args.summary_type}")

    # Run summarization with error handling
    try:
        applied_callbacks = [PrintProgressCallback()] if args.verbose else []
        summary = summarization_chain.invoke(split_docs, callbacks=applied_callbacks)

        logger.info("summarization complete")

        if 'output_text' not in summary:
            logger.error("summarization completed but no output was generated")
            sys.exit(1)

        print(summary['output_text'])
    except KeyboardInterrupt:
        logger.error("\nsummarization interrupted by user")
        sys.exit(130)
    except Exception as e:
        logger.error(f"summarization failed: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()
