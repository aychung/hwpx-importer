import unittest
import xml.etree.ElementTree as ET

import plugin


HWPX_NS = "http://www.hancom.co.kr/hwpml/2011/paragraph"


class HwpxParagraphConversionTests(unittest.TestCase):
    def test_text_empty_and_break_paragraphs_use_js_converter_tags(self):
        xml = f"""\
<hp:sec xmlns:hp="{HWPX_NS}">
  <hp:p>
    <hp:run>
      <hp:t>안녕 &amp; &lt;태그&gt;</hp:t>
    </hp:run>
  </hp:p>
  <hp:p/>
  <hp:p>
    <hp:run>
      <hp:t>첫줄</hp:t>
      <hp:lineBreak/>
      <hp:t>둘째줄</hp:t>
    </hp:run>
  </hp:p>
</hp:sec>
"""

        paragraphs = plugin.extract_paragraphs_from_section(xml.encode("utf-8"))

        self.assertEqual(
            paragraphs,
            [
                '<p class="text">\n안녕 &amp; &lt;태그&gt;\n</p>',
                "<br/>",
                '<p class="text">\n첫줄<br/>둘째줄\n</p>',
            ],
        )

    def test_generated_document_remains_valid_xhtml(self):
        body_html = "\n".join(
            [
                '<p class="text">\n본문 &amp; 제목\n</p>',
                "<br/>",
            ]
        )

        xhtml = plugin.build_xhtml_document("제목 & 부제", body_html)

        ET.fromstring(xhtml)

    def test_empty_text_block_uses_break_tag(self):
        self.assertEqual(plugin.render_text_block(""), "<br/>")


if __name__ == "__main__":
    unittest.main()
