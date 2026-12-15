from crm_lifecycle_etl.src.extract import load_csv_files

datasets = load_csv_files()

print("\nExtraction completed successfully!")

print("\nSample lead records:")
print(datasets["leads"].head())