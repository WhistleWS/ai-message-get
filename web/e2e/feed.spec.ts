import { expect, test } from "@playwright/test";

test("home page shows the feed shell", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "My Feed" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Trending" })).toBeVisible();
});
