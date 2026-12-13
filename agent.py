import os
import requests
from google import genai


def generate_news_post() -> str:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is missing.")

    client = genai.Client(api_key=api_key)
    prompt = (
        "তুমি 'জনতার কণ্ঠ' ফেসবুক পেইজের একজন দক্ষ সংবাদ সম্পাদক।\n"
        "আজকের একটি গুরুত্বপূর্ণ, তথ্যবহুল ও পাঠকপ্রিয় সংবাদ বা জনসচেতনতামূলক সংক্ষিপ্ত প্রতিবেদন লেখো।\n"
        "সঠিক ও সহজ বাংলায় লেখো (যাতে সহজেই ৫-৬টি বাংলা/ইংরেজি যুক্তাক্ষর থাকে)।\n"
        "কোনো ভূমিকা বা বাড়তি কথা না লিখে সরাসরি ফেসবুক পোস্টের লেখাটি দাও।"
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )

    text = (response.text or "").strip()
    if not text:
        raise RuntimeError("Gemini returned empty content.")
    return text


def post_to_facebook(message: str) -> None:
    page_id = os.environ.get("FB_PAGE_ID")
    access_token = os.environ.get("FB_PAGE_ACCESS_TOKEN")

    if not page_id or not access_token:
        raise ValueError("FB_PAGE_ID or FB_PAGE_ACCESS_TOKEN environment variable is missing.")

    url = f"https://graph.facebook.com/v22.0/{page_id}/feed"
    payload = {
        "message": message,
        "access_token": access_token,
    }

    resp = requests.post(url, data=payload, timeout=30)
    data = resp.json()

    if resp.status_code != 200 or "error" in data:
        raise RuntimeError(f"Facebook API error: {data}")

    print("Posted successfully. Post ID:", data.get("id"))


if __name__ == "__main__":
    post_text = generate_news_post()
    post_to_facebook(post_text)
