from ollama import Client


class OllamaClient:
    def __init__(
        self,
        host: str,
        embedding_model: str,
        generation_model: str,
        num_gpu: int | None = None,
    ) -> None:
        self._client = Client(host=host)
        self._embedding_model = embedding_model
        self._generation_model = generation_model
        self._num_gpu = num_gpu

    def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        response = self._client.embed(
            model=self._embedding_model,
            input=texts,
        )
        embeddings = response.embeddings
        if len(embeddings) != len(texts):
            raise RuntimeError(
                "Ollama returned {} embeddings for {} texts.".format(
                    len(embeddings), len(texts)
                )
            )
        return embeddings

    def generate(self, prompt: str) -> str:
        response = self._client.generate(
            model=self._generation_model,
            prompt=prompt,
            stream=False,
            options=(
                {"num_gpu": self._num_gpu}
                if self._num_gpu is not None
                else None
            ),
        )
        answer = response.response.strip()
        if not answer:
            raise RuntimeError("Ollama returned an empty answer.")
        return answer
