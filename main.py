import asyncio
from TikTokApi import TikTokApi
import csv
import requests



ms_tokens = [
"4IBEQGE96ok0ZvwlGGzjQVDieJVcsXtN7Wiuui26Mix58mGrPRw26wstJbDHY2wQNrxzeZdlKpVlF84gw2caDVxlQuCliWksC9SmgfB1CLh88n16-P5Qp3uWQBXBbnlGUxyueEKlNDU",
"V818eOFpVkp3J2WAzyCpvKYs-B79_865YnNvJYOMb75LLRTGdFVwddnqchWWpEA1jCAroNiZ7FA2tFct6SAggVsycKSvvmwv0fkmBwA8ZFB-9B-KryV_qSpYdtBD-3fZOKGPfuDG6RA"
]
# This function now accepts the 'api' object and handles the core scraping logic.
async def scrape_and_save(api, hashtag_name, max_videos):
    fieldnames = [
        'video_id', 'description', 'create_time', 'author_username', 
        'play_count', 'like_count', 'comment_count', 'share_count', 'music_title'
    ]

    # Open the CSV file in write mode
    with open(f'{hashtag_name}_videos.csv', 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        tag = api.hashtag(name=hashtag_name)
        video_count = 0
        print(f"Starting scrape for hashtag: #{hashtag_name}...")

        async for video in tag.videos(count=max_videos):
            if video_count >= max_videos:
                break

            video_data = {
                'video_id': video.id,
                'description': video.desc,
                'create_time': video.create_time,
                'author_username': video.author.unique_id,
                'play_count': video.stats['playCount'],
                'like_count': video.stats['diggCount'],
                'comment_count': video.stats['commentCount'],
                'share_count': video.stats['shareCount'],
                'music_title': video.music.title
            }
            
            writer.writerow(video_data)

            video_count += 1
            print(f"Scraped and saved video {video_count}/{max_videos} for #{hashtag_name}")

    print(f"Finished! Data saved to {hashtag_name}_videos.csv")

# The main entry point for your async code.
async def main():
    # Your proxy details
    proxy_auth = 'swX8Ftc0FQbWwJzj:fWgjhQ3Vfy2XRE0r'
    proxy_host = 'geo.iproyal.com:12321'
    
    # Correct proxy config for Playwright
    proxy_config = {
        "server": f"http://{proxy_host}",
        "username": proxy_auth.split(':')[0],
        "password": proxy_auth.split(':')[1],
    }
    print(f"Using proxy server: {proxy_config['server']} with username {proxy_config['username']}")
    
    async with TikTokApi() as api:
        # Create the session(s) here, once.
        print(f"Creating session with proxy {proxy_host}...")
        await api.create_sessions(
            num_sessions=1, 
            sleep_after=3,
            headless=False,  # This makes the browser window visible
            proxies=[proxy_config],
            timeout=100000
            #ms_tokens= ms_tokens,
            #browser="webkit",
        )
        tag = api.hashtag(name="funny")
        print(f"Fetching videos for hashtag: #funny")
        print(tag)
        with open('funny_videos.csv', 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['video_id', 'description', 'create_time', 'author_username', 
                          'play_count', 'like_count', 'comment_count', 'share_count', 'music_title']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
        async for video in tag.videos(count=30):
            print(video, flush=True)
            print(video.as_dict, flush=True)
            writer.writerow(video.as_dict)  

        # Now, call your scraping function and pass the initialized api object.
      #  await scrape_and_save(api, "auspol", 100)

if __name__ == "__main__":
    # This starts the one and only event loop for your whole script.
    asyncio.run(main())