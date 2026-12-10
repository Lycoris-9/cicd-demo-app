import json
import unittest
from urllib.request import urlopen
from urllib.error import HTTPError
from http.server import HTTPServer
from threading import Thread

from src.server import CalculatorHandler


class ServerTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), CalculatorHandler)
        cls.thread = Thread(target=cls.server.serve_forever)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_health(self):
        with urlopen(self.base_url + "/health") as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(json.loads(response.read()), {"status": "ok"})

    def test_add(self):
        with urlopen(self.base_url + "/add?a=2&b=3") as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(json.loads(response.read())["result"], 5)

    def test_invalid_numbers(self):
        with self.assertRaises(HTTPError) as error:
            urlopen(self.base_url + "/add?a=abc&b=3")
        self.assertEqual(error.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
