import io
import json
import pathlib
import sys
import unittest
import urllib.error
from email.message import Message

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "src"))

from grand6 import Grand6, Grand6Error  # noqa: E402

FIXTURES = pathlib.Path(__file__).parent / "fixtures"


def fixture(name):
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


class Api:
    """Stands in for urlopen: hands out the given answers in order."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.requests = []

    def __call__(self, request, timeout):
        self.requests.append(request)
        status, body, headers = self.answers.pop(0)
        data = io.BytesIO(json.dumps(body).encode())
        if status == 200:
            return data
        message = Message()
        for name, value in headers.items():
            message[name] = value
        raise urllib.error.HTTPError(request.full_url, status, "error", message, data)


def ok(body):
    return (200, body, {})


def limited(seconds):
    return (429, {"error": {"code": "rate_limited", "message": "Wait."}}, {"Retry-After": str(seconds)})


class ClientTest(unittest.TestCase):
    def test_reads_a_list_and_sends_the_key(self):
        api = Api(ok(fixture("safes")))
        page = Grand6("secret", lang="de", opener=api).list("safes", q="laundry", spoilers=False, region=None)
        self.assertEqual(page["data"][0]["attrs"]["code_type"], "fixed")
        url = api.requests[0].full_url
        self.assertEqual(url, "https://api.grand6.dev/v1/safes?q=laundry&spoilers=false&lang=de")
        self.assertEqual(api.requests[0].get_header("X-api-key"), "secret")

    def test_sends_no_key_header_without_a_key(self):
        api = Api(ok(fixture("safes")))
        Grand6(opener=api).list("safes")
        self.assertIsNone(api.requests[0].get_header("X-api-key"))

    def test_all_follows_the_cursor(self):
        api = Api(
            ok({"data": [{"slug": "a"}], "meta": {"total": 2, "limit": 1, "next_cursor": "next"}}),
            ok({"data": [{"slug": "b"}], "meta": {"total": 2, "limit": 1, "next_cursor": None}}),
        )
        slugs = [entry["slug"] for entry in Grand6(opener=api).all("vehicles", limit=1)]
        self.assertEqual(slugs, ["a", "b"])
        self.assertIn("cursor=next", api.requests[1].full_url)

    def test_waits_and_tries_again_after_429(self):
        api, waits = Api(limited(3), ok(fixture("news"))), []
        page = Grand6(opener=api, sleep=waits.append).news(limit=3)
        self.assertEqual(waits, [3.0])
        self.assertTrue(page["data"][0]["title"])

    def test_gives_up_when_the_wait_is_too_long(self):
        api, waits = Api(limited(900)), []
        with self.assertRaises(Grand6Error) as caught:
            Grand6(opener=api, sleep=waits.append).list("safes")
        self.assertEqual((caught.exception.status, caught.exception.retry_after, waits), (429, 900.0, []))

    def test_reports_the_code_of_an_error(self):
        api = Api((404, {"error": {"code": "not_found", "message": "No such place."}}, {}))
        with self.assertRaises(Grand6Error) as caught:
            Grand6(opener=api).get("places", "nope")
        self.assertEqual((caught.exception.code, str(caught.exception)), ("not_found", "No such place."))

    def test_refuses_addresses_that_lead_elsewhere(self):
        grand6 = Grand6(opener=Api())
        for call in (lambda: grand6.get("places", ".."), lambda: grand6.list("secrets")):
            with self.assertRaises(ValueError):
                call()
        self.assertEqual(grand6.url("/v1/places/a%2Fb"), "https://api.grand6.dev/v1/places/a%2Fb")


if __name__ == "__main__":
    unittest.main()
