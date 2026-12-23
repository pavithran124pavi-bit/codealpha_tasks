# FAQ Chatbot
CodeAlpha AI Internship, Task 2. Answers questions about a sample online store.

## How it works
1. FAQs are stored in `faqs.csv` (sample data)
2. NLTK tokenizes and stems the text; punctuation and stop words are removed
3. Questions become TF-IDF vectors
4. Cosine similarity picks the closest FAQ; below 0.3 the bot says it does not know

## Run
    pip install -r requirements.txt
    streamlit run app.py
