import { expect, test } from "@playwright/test";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { WORKERS } from "./workers";

// The AI-vision lane: captures the pack pages and grades each screenshot
// against a rubric with a vision model on the z.ai path. The lane runs
// only when CRM_VISION_E2E=1 and ZAI_API_KEY name it, and skips
// otherwise, so the default suite stays hermetic with no network call
// and no model call. The playwright config collects this spec in the
// supplychain branch only, so the default run sees no vision test.

const FLAG = process.env.CRM_VISION_E2E === "1";
const KEY = process.env.ZAI_API_KEY ?? "";
const PACK = process.env.CRM_DOMAIN ?? "insurance";
// The endpoint and the model pin sit in one place, with overrides.
const ENDPOINT =
  process.env.VISION_ENDPOINT ??
  "https://api.z.ai/api/paas/v4/chat/completions";
const MODEL = process.env.VISION_MODEL ?? "glm-4.5v";
const MAX_TOKENS = 1024;
const RESULTS = join("e2e", "test-results", "vision");

interface RubricSection {
  words: string[];
  layout: string[];
}

const RUBRIC: Record<string, Record<string, RubricSection> | undefined> =
  JSON.parse(readFileSync(join("e2e", "vision_rubric.json"), "utf8")) as Record<
    string,
    Record<string, RubricSection> | undefined
  >;

const report: { page: string; pass: boolean; findings: string[] }[] = [];

test.use({ storageState: WORKERS.marta.storage });

// eslint-disable-next-line playwright/no-skipped-test
test.skip(
  !FLAG || !KEY,
  "the vision lane runs only with CRM_VISION_E2E=1 and ZAI_API_KEY",
);

test.beforeAll(() => {
  mkdirSync(RESULTS, { recursive: true });
});

test.afterAll(() => {
  if (!FLAG || !KEY) return;
  writeFileSync(
    join(RESULTS, "vision-report.json"),
    JSON.stringify(report, null, 1) + "\n",
  );
});

async function grade(pageName: string, file: string) {
  const entry = RUBRIC[PACK]?.[pageName];
  if (!entry)
    throw new Error(`the rubric carries no ${PACK}/${pageName} section`);

  const dataUrl = `data:image/png;base64,${readFileSync(file).toString("base64")}`;
  const prompt = [
    "You grade one screenshot of a web page against a rubric.",
    `The page must show these words: ${entry.words.join(", ")}.`,
    "The page must satisfy these layout rules:",
    ...entry.layout.map((rule) => `- ${rule}`),
    'Answer with JSON only: {"page": "<page>", "pass": true|false, "findings": ["..."]}.',
    "List every failed check in findings. When everything passes, findings is empty.",
  ].join("\n");
  const response = await fetch(ENDPOINT, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${KEY}`,
    },
    body: JSON.stringify({
      model: MODEL,
      max_tokens: MAX_TOKENS,
      messages: [
        {
          role: "user",
          content: [
            { type: "image_url", image_url: { url: dataUrl } },
            { type: "text", text: prompt },
          ],
        },
      ],
    }),
  });
  if (!response.ok) {
    const body = await response.text();
    throw new Error(
      `the vision call failed: ${String(response.status)} ${body}`,
    );
  }
  const payload = (await response.json()) as {
    choices?: { message?: { content?: string } }[];
  };
  const text = payload.choices?.[0]?.message?.content ?? "";
  const start = text.indexOf("{");
  const end = text.lastIndexOf("}");
  if (start < 0 || end <= start)
    throw new Error(`the vision answer carries no JSON: ${text}`);
  const verdict = JSON.parse(text.slice(start, end + 1)) as {
    page: string;
    pass: boolean;
    findings?: string[];
  };
  const findings = verdict.findings ?? [];
  report.push({
    page: pageName,
    pass: verdict.pass,
    findings,
  });
  return verdict;
}

const cases = [
  { name: "queue", shot: "queue.png", path: "/" },
  { name: "scoreboard", shot: "scoreboard.png", path: "/scoreboard" },
  { name: "settings", shot: "settings.png", path: "/settings" },
] as const;

for (const entry of cases) {
  test(`the vision rubric grades the ${entry.name}`, async ({ page }) => {
    await page.goto(entry.path);
    await expect(page.locator("body")).toBeVisible();
    const file = join(RESULTS, entry.shot);
    await page.screenshot({ path: file, fullPage: true });
    const verdict = await grade(entry.name, file);
    expect(verdict.pass, verdict.findings?.join("; ") ?? "").toBe(true);
  });
}

test("the vision rubric grades one order release", async ({ page }) => {
  await page.goto("/");
  await page
    .getByRole("link", { name: /^ORD-\d{4}/ })
    .first()
    .click();
  await expect(page).toHaveURL(/\/cases\/ORD-\d{4}/);
  const file = join(RESULTS, "case.png");
  await page.screenshot({ path: file, fullPage: true });
  const verdict = await grade("case", file);
  expect(verdict.pass, verdict.findings?.join("; ") ?? "").toBe(true);
});
