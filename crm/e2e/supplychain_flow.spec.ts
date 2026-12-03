import { expect, test } from "@playwright/test";
import { mkdirSync } from "node:fs";
import { join } from "node:path";
import { WORKERS } from "./workers";

// This spec walks the fulfillment desk flow of the supplychain pack. The
// playwright config runs it only on CRM_DOMAIN=supplychain, and leaves it
// out of the default insurance run. With WIKI_SHOTS_DIR named, the spec
// captures each main step for the documentation pages, with no key and no
// model call.

const OUT = process.env.WIKI_SHOTS_DIR;

async function shot(page: import("@playwright/test").Page, name: string) {
  if (!OUT) return;
  mkdirSync(OUT, { recursive: true });
  await page.screenshot({ path: join(OUT, `${name}.png`), fullPage: true });
}

test.describe("the fulfillment lead's queue", () => {
  test.use({ storageState: WORKERS.devin.storage });

  test("the fulfillment desk queue lists the seed releases", async ({
    page,
  }) => {
    await page.goto("/");
    await expect(
      page.getByRole("heading", { name: "Cases queue" }),
    ).toBeVisible();
    const row = page.getByRole("row").filter({ hasText: "ORD-2001" });
    await expect(row.getByText("Waiting")).toBeVisible();
    await expect(page.getByRole("link", { name: "ORD-2003" })).toBeVisible();
    await shot(page, "02-queue");
  });

  test("the fulfillment lead is signed in", async ({ page }) => {
    await page.goto("/scoreboard");
    const who = page.getByLabel("Signed in");
    await expect(who.getByText("Devin Okafor")).toBeVisible();
    await expect(who.getByText("Fulfillment Lead")).toBeVisible();
    await shot(page, "08-scoreboard");
  });

  test("an order release opens with the pack words", async ({ page }) => {
    await page.goto("/");
    await page.getByRole("link", { name: "ORD-2001" }).click();
    await expect(page).toHaveURL("/cases/ORD-2001");
    await expect(
      page.getByRole("heading", {
        name: /Ridgeline tent and Alpine sleeping bags/,
      }),
    ).toBeVisible();
    await expect(
      page.getByText("Casey Lundberg's order release"),
    ).toBeVisible();
    // The queue and the case page speak the fulfillment desk: the queue
    // column reads Order total, the incident line reads Received at, and
    // the agreement card carries the pack's rows.
    await page.goto("/");
    await expect(
      page.getByRole("columnheader", { name: "Order total" }),
    ).toBeVisible();
    await page.getByRole("link", { name: "ORD-2001" }).click();
    await expect(page.getByText("Received at")).toBeVisible();
    await expect(
      page.getByRole("heading", { name: "Fulfillment Agreement" }),
    ).toBeVisible();
    await expect(page.getByText("Ship-to region")).toBeVisible();
    await expect(page.getByText("Order value")).toBeVisible();
    await expect(page.getByText("Harborline Web Store")).toBeVisible();
    await shot(page, "04-case");
  });

  test("the settings page names the pack's approval limit", async ({
    page,
  }) => {
    await page.goto("/settings");
    await expect(
      page.getByRole("spinbutton", { name: "Approval limit" }),
    ).toHaveValue("5000.00");
    await shot(page, "09-settings");
  });
});
