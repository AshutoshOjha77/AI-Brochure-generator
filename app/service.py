from app.scraper import fetch_website_contents, fetch_website_links
from app.schemas import BrochureRequest, BrochureResponse
from openai import AsyncOpenAI
from dotenv import load_dotenv
import os
import json

load_dotenv(override=True)

gemini = AsyncOpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    api_key = os.getenv("GOOGLE_API_KEY")
)
if gemini.api_key and gemini.api_key.startswith('AQ.') and len(gemini.api_key)>10:
    print("API key looks good so far")
else:
    print("There might be a problem with your API key? Please visit the troubleshooting notebook!")   
system_prompt_link = """
You are a helpful assistant whose job is to select all links relevant to a company brochure 
(such as About Us, Products/Curriculum, Services, Contact, or Careers) and ignore social media, blog posts, or privacy links.
Respond in JSON as in this example:
{
    "links": [
        {"type": "about us", "url": "https://url.link/about-me"},
        {"type": "careers", "url": "https://full.url./carrers"}
    ]
}
"""

async def get_user_prompt_links(url: str):
    user_prompt_link = f"""I want you to selet the relevant links from this website {url} and decide the relevant links that are supposed make for
brochure for a company. Respond in Json format"""
    links = await fetch_website_links(url)
    user_prompt_link += "\n".join(links)
    return user_prompt_link

async def relevant_links(url:str):
    user_prompt = await get_user_prompt_links(url)
    response = await gemini.chat.completions.create(model="gemini-3.5-flash-lite", messages=[
        {"role": "system", "content": system_prompt_link},
        {"role": "user", "content": user_prompt},
    ], response_format={"type": "json_object"})
    result = response.choices[0].message.content
    content = json.loads(result)
    return content

async def fetch_all_contents_links(url: str):
    content = await fetch_website_contents(url)
    relevant = await relevant_links(url)
    result = f"## Contents: \n\n {content} \n\n ## Links: \n\n"
    for links in relevant["links"]:
        result += f"#links: {links["type"]}\n"
        result += await fetch_website_contents(links["url"])
    return result

brochure_system_prompt = """Your an expert assistant and your professional at making brochure for the companies. Select the relevant contents and links 
to make it look clean and professional for the potential Clients, Investors and recuriters. Format in markdown not in code blocks """

async def get_brochure_prompt(company_name: str, url: str):
    user_prompt = f"Your looking at {company_name} website."
    user_prompt += "I want you to slect the relevant links and contents to make the brochure for the company"
    user_prompt += await fetch_all_contents_links(url)
    user_prompt = user_prompt[:5_000]
    return user_prompt

async def create_brochure_stream(company_name: str, url: str):
    stream = await gemini.chat.completions.create(
        model="gemini-3.5-flash-lite", messages=[
            {"role": "system", "content": brochure_system_prompt},
            {"role": "user", "content": await get_brochure_prompt(company_name, url)}
        ], stream=True
    )
    async for chunks in stream:
        response = chunks.choices[0].delta.content or ""
        if response:
            yield response

async def create_brochure(company_name: str, url: str):
    response = await gemini.chat.completions.create(model="gemini-3.5-flash-lite",
                                              messages=[
                                                  {"role": "system", "content":brochure_system_prompt},
                                                  {"role": "user", "content": await get_brochure_prompt(company_name, url)}
                                              ])
    result = response.choices[0].message.content
    return result
