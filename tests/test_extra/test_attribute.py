"""Test attribute selectors."""
from .. import util
import soupsieve as sv


class TestAttribute(util.TestCase):
    """Test attribute selectors."""

    MARKUP = """
    <div id="div">
    <p id="0">Some text <span id="1"> in a paragraph</span>.</p>
    <a id="2" href="http://google.com">Link</a>
    <span id="3">Direct child</span>
    <pre id="pre">
    <span id="4">Child 1</span>
    <span id="5">Child 2</span>
    <span id="6">Child 3</span>
    </pre>
    </div>
    """

    def test_attribute_not_equal_no_quotes(self):
        """Test attribute with value that does not equal specified value (no quotes)."""

        # No quotes
        self.assert_selector(
            self.MARKUP,
            'body [id!=\\35]',
            ["div", "0", "1", "2", "3", "pre", "4", "6"],
            flags=util.HTML5
        )

    def test_attribute_not_equal_quotes(self):
        """Test attribute with value that does not equal specified value (quotes)."""

        # Quotes
        self.assert_selector(
            self.MARKUP,
            "body [id!='5']",
            ["div", "0", "1", "2", "3", "pre", "4", "6"],
            flags=util.HTML5
        )

    def test_attribute_not_equal_double_quotes(self):
        """Test attribute with value that does not equal specified value (double quotes)."""

        # Double quotes
        self.assert_selector(
            self.MARKUP,
            'body [id!="5"]',
            ["div", "0", "1", "2", "3", "pre", "4", "6"],
            flags=util.HTML5
        )

    def test_bad_attribute_unclused(self):
        """Test bad attribute fails for syntax error, not timeout error."""

        import platform

        if platform.system() == 'Windows':
            with self.assertRaises(sv.SelectorSyntaxError):
                sv.compile('[a="' + ('x' * 300))
        else:
            import signal

            def timeout_handler(signum, frame):
                raise TimeoutError

            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(3)

            passed = False
            try:
                with self.assertRaises(sv.SelectorSyntaxError):
                    sv.compile('[a="' + ('x' * 300))
                passed = True
            except TimeoutError:
                pass
            finally:
                signal.alarm(0)
            self.assertTrue(passed)

    def test_bad_value_unclosed_quotes(self):
        """Test unclosed quoted values fail for syntax error, not timeout error."""

        import platform

        patterns = [
            "[a='" + ('x' * 300),
            ':lang("' + ('x' * 300),
            ":lang('" + ('x' * 300),
            ':-soup-contains("' + ('x' * 300),
            ":-soup-contains('" + ('x' * 300)
        ]

        if platform.system() == 'Windows':
            for pattern in patterns:
                with self.assertRaises(sv.SelectorSyntaxError):
                    sv.compile(pattern)
        else:
            import signal

            def timeout_handler(signum, frame):
                raise TimeoutError

            timed_out = []
            for pattern in patterns:
                signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(3)

                try:
                    with self.assertRaises(sv.SelectorSyntaxError):
                        sv.compile(pattern)
                except TimeoutError:
                    timed_out.append(pattern[:20])
                finally:
                    signal.alarm(0)
            self.assertEqual(timed_out, [])
