import csv
from pathlib import Path
from src.asl_gloss.translator import EnglishToASLGlossTranslator


def test_all_csv_cases() -> None:
    """Test all cases from CSV and provide detailed failure report."""
    translator = EnglishToASLGlossTranslator()
    csv_path = Path(__file__).parent.parent / "data" / "evaluation" / "dev_sentences_old.csv"
    
    failures = []
    passed = 0
    
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, 1):
            english_input = row["english_sentence"]
            expected_output = row["expected_gloss"]
            actual_output = translator.translate(english_input)
            
            if actual_output == expected_output:
                passed += 1
            else:
                failures.append({
                    'case': i,
                    'input': english_input,
                    'expected': expected_output,
                    'actual': actual_output
                })
    
    # Report results
    total = passed + len(failures)
    print(f"\nTest Results: {passed}/{total} passed ({passed/total*100:.1f}%)")
    
    if failures:
        print("\nFailures:")
        for failure in failures:
            print(f"Case {failure['case']}: {failure['input']}")
            print(f"  Expected: {failure['expected']}")
            print(f"  Actual:   {failure['actual']}")
            print()
    
    # Assert that all tests passed
    assert len(failures) == 0, f"{len(failures)} test cases failed"

