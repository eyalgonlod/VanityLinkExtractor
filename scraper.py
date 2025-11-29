from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time
import multiprocessing


def scrape_game(game_urls, username):
    driver = webdriver.Chrome()
    wait = WebDriverWait(driver, 10)

    try:
        # Log in with the assigned account
        driver.get("https://www.roblox.com/login")
        wait.until(EC.presence_of_element_located((By.ID, "login-username")))

        driver.find_element(By.ID, "login-username").send_keys(username)
        driver.find_element(By.ID, "login-password").send_keys("eee97950")
        driver.find_element(By.ID, "login-button").click()

        # Wait and check if login succeeded
        time.sleep(5)
        driver.get("https://www.roblox.com/home")
        if "home" in driver.current_url and "login" not in driver.current_url:
            processed_count = 0
            for game_url in game_urls:
                try:
                    driver.get(game_url)
                    time.sleep(3)  # wait for page to load

                    social_buttons = driver.find_elements(By.CSS_SELECTOR, ".btn-secondary-lg.border")
                    for button in social_buttons:
                        original_handles = driver.window_handles
                        button.click()
                        time.sleep(1)  # wait for new tab to open

                        if len(driver.window_handles) > len(original_handles):
                            for handle in driver.window_handles:
                                if handle not in original_handles:
                                    driver.switch_to.window(handle)
                                    discord_url = driver.current_url
                                    driver.close()  # close the new tab
                                    driver.switch_to.window(driver.window_handles[0])
                                    if "discord" in discord_url.lower():
                                        print(f"{discord_url}     {game_url}")
                                    break
                    processed_count += 1
                except Exception as e:
                    print(f"Error processing {game_url} for {username}: {e}")
            print(f"Processed {processed_count} games with {username}")
        else:
            print(f"Login failed for {username}, skipping this process.")

    finally:
        driver.quit()


def get_game_urls():
    driver = webdriver.Chrome()
    try:
        driver.get("https://www.roblox.com/charts#/?device=computer&country=all")

        # Scroll to load all games
        last_height = driver.execute_script("return document.body.scrollHeight")
        while True:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)  # Wait for new content to load
            new_height = driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height

        # Collect all game URLs
        game_elements = driver.find_elements(By.CSS_SELECTOR, "a.game-card-link")
        game_urls = list(dict.fromkeys(
            [game.get_attribute("href") for game in game_elements if game.get_attribute("href")]))  # Deduplicate
        print(f"Collected {len(game_urls)} unique game URLs")
        return game_urls

    finally:
        driver.quit()


if __name__ == "__main__":
    usernames = ["agg2494", "gwadadasd2", "gadadadadhg2"]

    # Get all game URLs
    game_urls = get_game_urls()

    # Split URLs into chunks for 3 processes
    chunk_size = max(1, len(game_urls) // 3)
    url_chunks = [game_urls[i:i + chunk_size] for i in range(0, len(game_urls), chunk_size)]
    if len(url_chunks) > len(usernames):  # Ensure no empty chunks
        url_chunks = url_chunks[:len(usernames)]
    elif len(url_chunks) < len(usernames):
        url_chunks.extend([[] for _ in range(len(usernames) - len(url_chunks))])

    # Run 3 processes with assigned accounts
    with multiprocessing.Pool(processes=3) as pool:
        pool.starmap(scrape_game, [(chunk, username) for chunk, username in zip(url_chunks, usernames)])