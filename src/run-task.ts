/**
 * Browser Use Cloud — BU Agent API (v3)
 * Set BROWSER_USE_API_KEY in `.env` or the environment.
 */
import "dotenv/config";
import { BrowserUse } from "browser-use-sdk/v3";

const prompt =
  process.argv.slice(2).join(" ").trim() ||
  "Open https://news.ycombinator.com and return the title of the top story.";

async function main() {
  if (!process.env.BROWSER_USE_API_KEY) {
    console.error("Missing BROWSER_USE_API_KEY.");
    console.error("Copy .env.example to .env and add your key from:");
    console.error("https://cloud.browser-use.com/settings?tab=api-keys");
    process.exit(1);
  }

  const client = new BrowserUse();
  const result = await client.run(prompt);

  console.log("--- output ---");
  console.log(result.output);
  if (result.liveUrl) {
    console.log("--- live ---");
    console.log(result.liveUrl);
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
