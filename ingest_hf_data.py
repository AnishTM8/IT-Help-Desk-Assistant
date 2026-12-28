import chromadb
from datasets import load_dataset
import pandas as pd

# 1. Download both tables from Hugging Face (cached locally after first run)
print("Loading tickets and comments...")
tickets_df = load_dataset(
    "mindweave/help-desk-tickets", "tickets", split="train"
).to_pandas()
comments_df = load_dataset(
    "mindweave/help-desk-tickets", "comments", split="train"
).to_pandas()

# 2. Group comments by ticket_id so each ticket has its full thread
#    (Convert column names to lowercase just in case)
comments_col = (
    "body" if "body" in comments_df.columns else comments_df.columns[-1]
)
grouped_comments = (
    comments_df.groupby("ticket_id")[comments_col]
    .apply(lambda texts: "\n- ".join(str(t) for t in texts))
    .to_dict()
)

# 3. Connect to your local ChromaDB and create a collection for these 1,000 tickets
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(name="helpdesk_tickets")

documents, ids, metadatas = [], [], []

for _, row in tickets_df.iterrows():
  tid = row["ticket_id"]
  thread = grouped_comments.get(tid, "No comments recorded.")

  # Combine the ticket fields into one readable document for the AI
  doc_text = (
      f"Ticket #{tid} | Priority: {row['priority']} | Status:"
      f" {row['status']}\nService: {row['affected_service']}\nSummary:"
      f" {row['summary']}\nDescription: {row['description']}\nTechnician"
      f" Notes:\n- {thread}"
  )

  documents.append(doc_text)
  ids.append(f"ticket_{tid}")
  metadatas.append({
      "source": f"ticket_{tid}",
      "priority": str(row["priority"]),
      "status": str(row["status"]),
      "service": str(row["affected_service"]),
  })

# 4. Upload to ChromaDB in batches of 200 (keeps memory clean & fast)
batch_size = 200
for i in range(0, len(documents), batch_size):
  collection.upsert(
      documents=documents[i : i + batch_size],
      ids=ids[i : i + batch_size],
      metadatas=metadatas[i : i + batch_size],
  )
  print(
      f"Indexed {min(i + batch_size, len(documents))}/{len(documents)}"
      " tickets..."
  )

print("\nDone! All 1,000 tickets are now searchable in ChromaDB.")