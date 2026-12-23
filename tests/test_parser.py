import unittest
import xml.etree.ElementTree as ET

from parser import compile, parsefle
from main import HTML_DIR


class ParserTests(unittest.TestCase):
    def render(self, snippet):
        return "".join(compile(ET.fromstring("<xml>" + snippet + "</xml>"))[1])

    def test_mixed_text_and_children(self):
        self.assertEqual(
            self.render("<p>Hello <b>world</b>!<br/>Next line.</p>"),
            "<p>Hello <b>world</b>!<br>Next line.</p>",
        )

    def test_nested_text_and_tails(self):
        self.assertEqual(
            self.render("<p>A <b>B <i>C</i> D</b> E <em>F</em> G</p>"),
            "<p>A <b>B <i>C</i> D</b> E <em>F</em> G</p>",
        )

    def test_python_code_keeps_indentation(self):
        self.assertEqual(
            self.render("<pre><code>if x &lt; 3:\n    print(x)\n\t# comment</code></pre>"),
            "<pre><code>if x &lt; 3:\n    print(x)\n\t# comment</code></pre>",
        )

    def test_html_example_is_escaped(self):
        self.assertEqual(
            self.render("<code>&lt;div&gt; &amp; &lt;/div&gt;</code>"),
            "<code>&lt;div&gt; &amp; &lt;/div&gt;</code>",
        )

    def test_attributes_are_escaped(self):
        self.assertEqual(
            self.render('<img alt="A &quot;B&quot; &amp; C" src="logo.svg"/>'),
            '<img alt="A &quot;B&quot; &amp; C" src="logo.svg">',
        )

    def test_void_elements_do_not_have_closing_tags(self):
        self.assertEqual(
            self.render('<p>A<br/>B<img src="logo.svg"/><hr/><input/></p>'),
            '<p>A<br>B<img src="logo.svg"><hr><input></p>',
        )

    def test_script_tag_is_closed(self):
        self.assertEqual(
            self.render('<js src="/app.js"/>'),
            '<script src="/app.js"></script>',
        )

    def test_shared_navigation_and_head_render(self):
        output = parsefle(HTML_DIR / "index.xml")
        self.assertIn('<link rel="stylesheet" href="/index.css">', output)
        self.assertIn("<title>FreeCode | {titlesign}</title>", output)
        self.assertIn('href="/"', output)
        self.assertIn('href="/course/python"', output)


if __name__ == "__main__":
    unittest.main()
