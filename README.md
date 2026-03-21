💸 Expense Analyzer App (Streamlit)

 A simple yet powerful Expense Tracking Dashboard built with Streamlit, Pandas, and Plotly.
 Upload your bank transaction CSV and instantly visualize your spending.

🚀 Features

   📂 Upload any CSV file (bank statements supported)

   🧠 Smart data cleaning (handles messy real-world data)

   💰 Automatic amount parsing (₹, commas, mixed formats)

   📅 Flexible date parsing (multiple formats supported)

   🔄 Debit / Credit separation

   🏷️ Custom category management (saved locally)

   📊 Ready for visualization with Plotly

   ⚡ Fast and interactive UI using Streamlit

🖥️ Demo Preview

   Upload your CSV → Clean data → Analyze expenses → Add categories → Visualize

📄 CSV Format

   The app is designed to work with any CSV, but ideally your file should include:

  ColumnName	      Description
   Date	         Transaction date
   Amount	       Transaction amount
   Debit/Credit	 Type of transaction

✅ The app automatically:

   Detects column names

   Handles different date formats

   Cleans currency symbols and commas

🧠 Data Processing Logic

   Converts amount safely using pd.to_numeric()

   Handles missing values gracefully

   Parses dates using flexible formats (mixed, dayfirst=True)

   Auto-cleans column names

   Drops invalid rows

🏷️ Category Management

   Add custom categories directly from UI

   Stored locally in categories.json

   Persistent across sessions

📊 Future Improvements

   📈 Monthly expense trends

   🥧 Pie chart visualization

   🔍 Search & filter transactions

   🗺️ Location-based expense tracking

   🤖 Auto-category suggestions using ML
   
🛠️ Tech Stack

   Frontend/UI: Streamlit

   Data Processing: Pandas

   Visualization: Plotly

   Storage: JSON (local)

🤝 Contributing

Pull requests are welcome!
If you find a bug or want to improve features, feel free to open an issue.
