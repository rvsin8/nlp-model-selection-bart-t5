import csv,hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from .route import run,validate,write_result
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
class TestFit(unittest.TestCase):
    def fixture(self,path,counts=(10,10)):
        with path.open("w",encoding="utf-8",newline="") as f:
            w=csv.writer(f);w.writerow(["best_model","cleaned_narrative"])
            for label,word,count in (("BART","orchard apples harvest",counts[0]),
                                      ("T5","ocean waves harbor",counts[1])):
                for i in range(count):w.writerow([label,f"{word} example {i}"])
        return path
    def test_seeded_synthetic_fit_and_source_receipt(self):
        with tempfile.TemporaryDirectory() as t:
            p=self.fixture(Path(t)/"fixture.csv")
            original=p.read_bytes();a=run(p);b=run(p)
            self.assertEqual(a,b)
            self.assertEqual(a["input_sha256"],hashlib.sha256(original).hexdigest())
            self.assertEqual((a["train_rows"],a["validation_rows"]),(16,4))
            self.assertEqual(a["label_counts"],{"BART":10,"T5":10})
            self.assertEqual(sum(map(sum,a["confusion_matrix_BART_T5"])),4)
            self.assertEqual(a["majority_baseline_accuracy"],.5)
            self.assertEqual(a["validation_accuracy"],1.)
            self.assertEqual(p.read_bytes(),original)
    def test_tiny_and_imbalanced_split_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            p=self.fixture(Path(t)/"tiny.csv",(2,2))
            with self.assertRaisesRegex(ValueError,"At least six"):run(p)
            p=self.fixture(Path(t)/"imbalanced.csv",(98,2))
            with self.assertRaisesRegex(ValueError,"both labels"):run(p)
    def test_cli_receipt_and_input_overwrite_guard(self):
        with tempfile.TemporaryDirectory() as t:
            p=self.fixture(Path(t)/"fixture.csv");original=p.read_bytes();out=Path(t)/"report.json"
            good=subprocess.run([sys.executable,"-B","-m","repro.route","--csv",str(p),"--output",str(out)],
                                capture_output=True,text=True)
            self.assertEqual(good.returncode,0,good.stderr)
            self.assertEqual(json.loads(out.read_text()),json.loads(good.stdout))
            bad=subprocess.run([sys.executable,"-B","-m","repro.route","--csv",str(p),"--output",str(p)],
                               capture_output=True,text=True)
            self.assertNotEqual(bad.returncode,0)
            self.assertIn("must not overwrite",bad.stderr)
            self.assertEqual(p.read_bytes(),original)
            alias=Path(t)/"alias.csv";alias.hardlink_to(p)
            bad=subprocess.run([sys.executable,"-B","-m","repro.route","--csv",str(p),"--output",str(alias)],
                               capture_output=True,text=True)
            self.assertNotEqual(bad.returncode,0)
            self.assertEqual(p.read_bytes(),original)
    def test_failed_atomic_replace_retains_previous_report(self):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/"report.json";path.write_text("previous")
            with patch("repro.route.os.replace",side_effect=OSError("simulated replacement failure")):
                with self.assertRaises(OSError):write_result(path,"next")
            self.assertEqual(path.read_text(),"previous")
            self.assertEqual(list(Path(t).iterdir()),[path])

if __name__=="__main__":unittest.main()
