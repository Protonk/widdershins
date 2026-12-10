"""The print verifier must notice a misplaced dot even with every checked-in master intact."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch
from xml.etree import ElementTree as ET

import build
from verify import verify


class PrintedDots(TestCase):
    def test_moved_survivor(self):
        render_svg = build.svg2rlg
        for name, panel, pitch in (("pause-strips", "four", 10), ("joined-strips", "seam", 11.5)):
            with self.subTest(panel=panel), TemporaryDirectory() as directory:
                altered = Path(directory) / f"{name}.svg"
                svg = ET.parse(build.HERE / "figures" / altered.name)
                dot = svg.find(f".//*[@data-panel='{panel}'][@data-h='7']")
                dot.set("cy", str(float(dot.get("cy")) + 4 * pitch))
                svg.write(altered, encoding="utf-8")

                def read_for_print(path):
                    return render_svg(str(altered) if Path(path).name == altered.name else path)

                pdf = Path(directory) / "misprinted.pdf"
                with patch.object(build, "svg2rlg", read_for_print):
                    build.build_pdf(pdf)
                with self.assertRaisesRegex(AssertionError, "printed survivor dots"):
                    verify(pdf)


if __name__ == "__main__":
    main()
