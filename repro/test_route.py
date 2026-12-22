import tempfile,unittest
from pathlib import Path
from .route import validate
class TestInputs(unittest.TestCase):
    def test_missing_input(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaisesRegex(FileNotFoundError,"No synthetic"):validate(Path(t)/"absent.csv")
    def test_missing_columns(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"bad.csv";p.write_text("wrongheader\n1\n")
            with self.assertRaisesRegex(ValueError,"Missing input columns"):validate(p)
    def test_missing_text(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"bad.csv";p.write_text("best_model,cleaned_narrative\nBART,\nT5,test\n")
            with self.assertRaisesRegex(ValueError,"blank/missing"):validate(p)
if __name__=="__main__":unittest.main()
