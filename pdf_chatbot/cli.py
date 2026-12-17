import argparse
from dataclasses import replace
from pathlib import Path

from ollama import ResponseError

from pdf_chatbot.config import Settings
from pdf_chatbot.ingestion import index_pdf
from pdf_chatbot.ollama_client import OllamaClient
from pdf_chatbot.rag import RagService
from pdf_chatbot.vector_store import VectorStore


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pdf-chatbot",
        description="Index PDFs and ask grounded questions with local Ollama models.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Index one or more PDF files.")
    add_parser.add_argument("pdfs", nargs="+", type=Path)
    add_parser.add_argument("--chunk-size", type=int)
    add_parser.add_argument("--chunk-overlap", type=int)

    ask_parser = subparsers.add_parser("ask", help="Ask a question about indexed PDFs.")
    ask_parser.add_argument("question")
    ask_parser.add_argument("--top-k", type=int)
    ask_parser.add_argument("--max-distance", type=float)
    return parser


def _settings_for_args(args: argparse.Namespace) -> Settings:
    settings = Settings.from_env()
    overrides = {}
    if getattr(args, "chunk_size", None) is not None:
        overrides["chunk_size"] = args.chunk_size
    if getattr(args, "chunk_overlap", None) is not None:
        overrides["chunk_overlap"] = args.chunk_overlap
    if getattr(args, "top_k", None) is not None:
        overrides["retrieval_top_k"] = args.top_k
    if getattr(args, "max_distance", None) is not None:
        overrides["max_cosine_distance"] = args.max_distance
    if overrides:
        settings = replace(settings, **overrides)
        settings.validate()
    return settings


def _create_store(settings: Settings) -> VectorStore:
    return VectorStore(settings.chroma_path, settings.collection_name)


def _create_ollama(settings: Settings) -> OllamaClient:
    return OllamaClient(
        host=settings.ollama_host,
        embedding_model=settings.embedding_model,
        generation_model=settings.generation_model,
        num_gpu=settings.ollama_num_gpu,
    )


def _index_pdfs(args: argparse.Namespace, settings: Settings) -> None:
    store = _create_store(settings)
    ollama = _create_ollama(settings)

    try:
        for pdf_path in args.pdfs:
            chunk_count = index_pdf(pdf_path, settings, ollama, store)
            if not chunk_count:
                print("{}: no extractable text found; skipped.".format(pdf_path))
                continue

            print("Indexed {} chunks from {}.".format(chunk_count, pdf_path))
    finally:
        store.close()


def _ask_question(args: argparse.Namespace, settings: Settings) -> None:
    store = _create_store(settings)
    service = RagService(
        settings=settings,
        ollama=_create_ollama(settings),
        store=store,
    )
    try:
        answer = service.answer(args.question)
        print(answer.text)
        if answer.sources:
            print("\nSources:")
            for source in answer.sources:
                print(
                    "- {} (page {})".format(
                        Path(source.source).name, source.page_number
                    )
                )
    finally:
        store.close()


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        settings = _settings_for_args(args)
        if args.command == "add":
            _index_pdfs(args, settings)
        else:
            _ask_question(args, settings)
    except ResponseError as error:
        message = "Ollama request failed: {}".format(error)
        if "cuda" in str(error).lower():
            message += " Set OLLAMA_NUM_GPU=0 to use CPU generation."
        parser.exit(status=1, message=message + "\n")
    except (FileNotFoundError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
