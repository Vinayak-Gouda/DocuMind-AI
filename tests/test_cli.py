import io
import sys
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

from ollama import ResponseError

from pdf_chatbot import cli


class CliTests(unittest.TestCase):
    def test_cuda_error_includes_cpu_workaround(self) -> None:
        error = ResponseError("CUDA runner failed", status_code=500)
        stderr = io.StringIO()
        with patch.object(sys, "argv", ["pdf-chatbot", "ask", "question"]):
            with patch.object(cli, "_settings_for_args", side_effect=error):
                with redirect_stderr(stderr):
                    with self.assertRaises(SystemExit) as raised:
                        cli.main()

        self.assertEqual(1, raised.exception.code)
        self.assertIn("OLLAMA_NUM_GPU=0", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
