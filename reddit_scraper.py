from typing import List
import os
import asyncio
from datetime import datetime, timedelta
import requests
import ollama
from dotenv import load_dotenv


load_dotenv()


two_weeks_ago = datetime.today() - timedelta(days=14) 
two_weeks_ago_str = two_weeks_ago.strftime('%Y-%m-%d')


async def process_topic(topic: str) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    }
    
    # Using public Reddit JSON API for search
    search_url = f"https://www.reddit.com/search.json?q={topic}&sort=top&t=month&limit=5"
    
    try:
        response = requests.get(search_url, headers=headers, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        posts = data.get("data", {}).get("children", [])
        if not posts:
            return f"No recent Reddit discussions found for '{topic}'."
            
        compiled_text = []
        for post in posts:
            post_data = post.get("data", {})
            title = post_data.get("title", "")
            selftext = post_data.get("selftext", "")
            compiled_text.append(f"Title: {title}\nContent: {selftext}")
            
        full_text = "\n\n---\n\n".join(compiled_text)
        
        system_prompt = f"""You are a Reddit analysis expert. 
        Analyze the provided Reddit posts and create a comprehensive summary including:
        - Main discussion points
        - Key opinions expressed
        - Any notable trends or patterns
        - Summarize the overall narrative, discussion points
        - Overall sentiment (positive/neutral/negative)"""
        
        user_prompt = f"Here are the top recent Reddit posts about '{topic}':\n\n{full_text}"
        
        client = ollama.Client(host=os.getenv("OLLAMA_HOST", "http://localhost:11434"))
        
        response = client.generate(
            model=os.getenv("OLLAMA_MODEL", "llama3.2"),
            prompt=f"{system_prompt}\n\nUser: {user_prompt}\nSummary:",
            options={
                "temperature": 0.4,
                "max_tokens": 800
            },
            stream=False
        )
        
        return response['response']
        
    except Exception as e:
        print(f"Error scraping Reddit for {topic}: {str(e)}")
        return f"Error retrieving Reddit discussions: {str(e)}"

async def scrape_reddit_topics(topics: List[str]) -> dict[str, dict]:
    """Process list of topics and return analysis results without MCP"""
    reddit_results = {}
    for topic in topics:
        summary = await process_topic(topic)
        reddit_results[topic] = summary
        await asyncio.sleep(2)  # Maintain rate limiting
        
    return {"reddit_analysis": reddit_results}
