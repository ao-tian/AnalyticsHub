"""
Main orchestrator script to generate all synthetic healthcare data.

This script runs all data generation scripts in the correct order to create
a comprehensive healthcare analytics dataset.
"""

import sys
import subprocess
from pathlib import Path


def run_script(script_path: Path):
    """Run a data generation script as a module."""
    # Run as a Python module using subprocess
    # This ensures proper package structure and imports
    script_name = script_path.stem
    
    # Get the project root (AnalyticsHub directory)
    # Script is at: AnalyticsHub/backend/scripts/data_generation/generate_all.py
    # So project root is 3 levels up
    project_root = script_path.parent.parent.parent.parent
    
    # Run the script as a module from project root
    # Module path: backend.scripts.data_generation.{script_name}
    result = subprocess.run(
        [sys.executable, '-m', f'backend.scripts.data_generation.{script_name}'],
        cwd=str(project_root),
        capture_output=False,
        text=True
    )
    
    if result.returncode != 0:
        raise RuntimeError(f"Script {script_name} failed with return code {result.returncode}")


def main():
    """Run all data generation scripts in sequence."""
    # Get the directory containing this script
    script_dir = Path(__file__).parent
    
    print("="*70)
    print("HEALTHCARE DATA GENERATION PIPELINE")
    print("="*70)
    print("\nThis script will generate synthetic data to complement your")
    print("real appointment and satisfaction datasets.\n")
    
    steps = [
        ("1. Generating Staff/Doctor Data", "generate_staff.py"),
        ("2. Generating Patient Master Data", "generate_patients.py"),
        ("3. Assigning Diagnoses to Visits", "generate_diagnoses.py"),
        ("4. Generating Billing/Revenue Data", "generate_billing.py"),
    ]
    
    for step_name, script_file in steps:
        print("\n" + "="*70)
        print(step_name)
        print("="*70)
        try:
            script_path = script_dir / script_file
            if not script_path.exists():
                print(f"❌ Script not found: {script_path}")
                continue
            run_script(script_path)
        except Exception as e:
            print(f"\n❌ Error in {step_name}:")
            print(f"   {str(e)}")
            import traceback
            traceback.print_exc()
            print("\nContinuing with next step...")
            continue
    
    print("\n" + "="*70)
    print("DATA GENERATION PIPELINE COMPLETE!")
    print("="*70)
    print("\n✅ Generated datasets:")
    print("   - Staff/Doctor data: data/raw/staff/staff.csv")
    print("   - Patient master data: data/raw/patients/patients.csv")
    print("   - Diagnosis assignments: data/raw/patients/diagnoses.csv")
    print("   - Billing records: data/raw/billing/billing.csv")
    print("\n📊 Next steps:")
    print("   1. Review the generated data files")
    print("   2. Run ETL pipeline to process and load data into database")
    print("   3. Create database schema and load data")
    print("   4. Build analytics queries and dashboards")
    print("\n" + "="*70)


if __name__ == '__main__':
    main()

