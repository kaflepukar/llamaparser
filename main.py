import os
import glob
import time
import json
import asyncio
from llama_cloud_services import LlamaParse
from settings import settings
from logger import get_logger

logger = get_logger()


class LlamaParser:
    def __init__(self):
        self.parser = LlamaParse(
            api_key=settings.LLAMAPARSE_API_KEY,
            use_vendor_multimodal_model=True,
            vendor_multimodal_model_name=settings.OPENAI_MODEL,
            num_workers=8,
            verbose=True,
            language="en",
            output_tables_as_HTML=True,
        )

    async def parse(self, file_path):
        """
        Parses a document and returns its content as a string.
        """
        try:
            result = await self.parser.aparse(file_path)
            documents = result.get_markdown_documents(split_by_page=False)
            content = "\n\n".join(doc.get_content() for doc in documents)
            logger.info("Number of characters:", extra={"total_length": len(content)})
            return content
        except Exception as e:
            logger.error(
                "Error parsing", extra={"file_path": file_path, "error": str(e)}
            )
            return None


async def main():
    parser = LlamaParser()
    raw_dir = "media/raw"
    processed_dir = "media/processed"
    os.makedirs(processed_dir, exist_ok=True)

    for file_path in glob.glob(os.path.join(raw_dir, "*")):
        if not os.path.isfile(file_path):
            continue
        filename = os.path.basename(file_path)
        output_path = os.path.join(processed_dir, f"{filename}.md")

        start = time.time()
        content = await parser.parse(file_path)
        elapsed = time.time() - start
        status = "success" if content and content.strip() else "fail"
        metadata = {
            "filename": filename,
            "time_seconds": round(elapsed, 3),
            "status": status,
        }
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content if content is not None else "[NO CONTENT]")
            f.write("\n\n---\nParse metadata:\n")
            f.write(json.dumps(metadata, indent=2, ensure_ascii=False))
        logger.info(f"Parsed {filename} in {elapsed:.2f}s, status: {status}")


if __name__ == "__main__":
    asyncio.run(main())
