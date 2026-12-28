from datasets import load_dataset

# Download the 'tickets' table from the Hugging Face dataset
tickets_ds = load_dataset("mindweave/help-desk-tickets", "tickets", split="train")

print(f"Total tickets downloaded: {len(tickets_ds)}\n")
print("Columns:", tickets_ds.column_names)
print("\nSample Ticket #1:")
print(tickets_ds[0])