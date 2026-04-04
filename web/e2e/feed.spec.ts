import { expect, test } from "@playwright/test";

test("home page shows the bilingual feed shell", async ({ page }) => {
  await page.goto("/");

  await expect(page.getByRole("heading", { name: "我的订阅" })).toBeVisible();
  await expect(page.getByRole("button", { name: "中文" })).toBeVisible();

  await page.getByRole("button", { name: "English" }).click();

  await expect(page.getByRole("heading", { name: "My Feed" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Trending" })).toBeVisible();
});
