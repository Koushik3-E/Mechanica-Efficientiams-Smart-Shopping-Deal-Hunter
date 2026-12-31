Smart Shopping & Deal Hunter
Python tools that help you decide whether an online deal is worth it, using a local AI model (Ollama).
Files
File	What it does	Needs
`deal_bot.py`	Searches live listings by product name and shows up to 5 deals	SerpApi key, `requests`, Ollama (for advice only)
`deal_hunter.py`	Web screen: paste reviews and prices to get Buy, Wait or Skip	`streamlit`, `requests`, Ollama
`deal_simple.py`	Short terminal version of the deal checker (copy the code from the chat and save it with this name)	`requests`, Ollama
Requirements
Python 3.8 or newer (a recent version is best)
Ollama, from https://ollama.com/download
About 8 GB RAM and 10 GB free storage (suggested, not an official minimum)
Setup
```bash
python -m pip install requests streamlit
ollama pull llama3.2
```
For `deal_bot.py`, create an account at https://serpapi.com and copy your API key. Check the current search limit of your plan.
Run
```bash
python deal_bot.py
python -m streamlit run deal_hunter.py
python deal_simple.py
```
`deal_bot.py` asks for your key. You can instead set it as an environment variable:
```bash
# Windows Command Prompt
set SERPAPI_KEY=your_key_here

# Mac or Linux
export SERPAPI_KEY=your_key_here
```
How deals are ranked (`deal_bot.py`)
Keeps listings whose title contains every word you typed.
Removes used and instalment listings, very cheap items (likely accessories) and anything over your budget.
Scores each one: 70% price and 30% rating (a missing rating counts as 3 out of 5).
Limitations
Only `deal_bot.py` fetches data online. None of the scripts reads a product link.
Accessories or other variants can still appear. Check the model and seller before paying.
The AI model can make mistakes, especially when reading reviews.
Troubleshooting
Problem	Fix
`ollama` is not recognized	Reopen the terminal or restart the laptop
AI advice unavailable	Make sure Ollama is running and the model is downloaded
Search failed (401)	Check your SerpApi key
No matching deals	Use a shorter product name or a higher budget
Security
Never upload your API key to GitHub or share it in code.
