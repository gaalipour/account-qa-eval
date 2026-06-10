const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  Header, Footer, AlignmentType, HeadingLevel, BorderStyle, WidthType,
  ShadingType, PageNumber, PageBreak, LevelFormat
} = require("docx");

const border = { style: BorderStyle.SINGLE, size: 1, color: "CCCCCC" };
const borders = { top: border, bottom: border, left: border, right: border };
const cellMargins = { top: 80, bottom: 80, left: 120, right: 120 };

function headerCell(text, width) {
  return new TableCell({
    borders, width: { size: width, type: WidthType.DXA },
    shading: { fill: "2B5797", type: ShadingType.CLEAR },
    margins: cellMargins,
    children: [new Paragraph({ children: [new TextRun({ text, bold: true, color: "FFFFFF", font: "Arial", size: 20 })] })]
  });
}

function cell(text, width, opts = {}) {
  return new TableCell({
    borders, width: { size: width, type: WidthType.DXA },
    shading: opts.shade ? { fill: "F2F2F2", type: ShadingType.CLEAR } : undefined,
    margins: cellMargins,
    children: [new Paragraph({ children: [new TextRun({ text, font: "Arial", size: 20, ...opts })] })]
  });
}

function scoreCell(text, score, width) {
  let color = "C00000";
  if (score >= 80) color = "2E7D32";
  else if (score >= 50) color = "E65100";
  return new TableCell({
    borders, width: { size: width, type: WidthType.DXA },
    margins: cellMargins,
    children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text, bold: true, font: "Arial", size: 20, color })] })]
  });
}

function h1(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_1, spacing: { before: 360, after: 200 }, children: [new TextRun({ text, font: "Arial", size: 32, bold: true, color: "2B5797" })] });
}

function h2(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_2, spacing: { before: 280, after: 160 }, children: [new TextRun({ text, font: "Arial", size: 26, bold: true, color: "2B5797" })] });
}

function h3(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_3, spacing: { before: 200, after: 120 }, children: [new TextRun({ text, font: "Arial", size: 22, bold: true, color: "404040" })] });
}

function p(text, opts = {}) {
  return new Paragraph({ spacing: { after: 120 }, children: [new TextRun({ text, font: "Arial", size: 21, ...opts })] });
}

function pMulti(runs) {
  return new Paragraph({ spacing: { after: 120 }, children: runs.map(r => new TextRun({ font: "Arial", size: 21, ...r })) });
}

const W = 9360;
const doc = new Document({
  styles: {
    default: { document: { run: { font: "Arial", size: 21 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { size: 32, bold: true, font: "Arial", color: "2B5797" }, paragraph: { spacing: { before: 360, after: 200 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { size: 26, bold: true, font: "Arial", color: "2B5797" }, paragraph: { spacing: { before: 280, after: 160 }, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true, run: { size: 22, bold: true, font: "Arial", color: "404040" }, paragraph: { spacing: { before: 200, after: 120 }, outlineLevel: 2 } },
    ]
  },
  numbering: {
    config: [
      { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
      { reference: "bullets2", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
      { reference: "bullets3", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
      { reference: "bullets4", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
      { reference: "bullets5", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
      { reference: "numbers", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    ]
  },
  sections: [
    // ── TITLE PAGE ──
    {
      properties: {
        page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } }
      },
      children: [
        new Paragraph({ spacing: { before: 3600 } }),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: "Account Q&A Agent", font: "Arial", size: 52, bold: true, color: "2B5797" })] }),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 100 }, children: [new TextRun({ text: "Evaluation-Driven Improvement", font: "Arial", size: 36, color: "404040" })] }),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 600 }, children: [new TextRun({ text: "Technical Report", font: "Arial", size: 28, color: "808080" })] }),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 }, border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "2B5797", space: 1 } }, children: [] }),
        new Paragraph({ spacing: { before: 400 } }),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 100 }, children: [new TextRun({ text: "Ghodrat Alipour", font: "Arial", size: 24 })] }),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 100 }, children: [new TextRun({ text: "June 10, 2026", font: "Arial", size: 22, color: "808080" })] }),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 100 }, children: [new TextRun({ text: "Arta Interview Exercise", font: "Arial", size: 22, color: "808080", italics: true })] }),
      ]
    },
    // ── MAIN CONTENT ──
    {
      properties: {
        page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } }
      },
      headers: {
        default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: "Account Q&A Eval Report", font: "Arial", size: 18, color: "808080", italics: true })] })] })
      },
      footers: {
        default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "Page ", font: "Arial", size: 18, color: "808080" }), new TextRun({ children: [PageNumber.CURRENT], font: "Arial", size: 18, color: "808080" })] })] })
      },
      children: [
        // ── 1. EXECUTIVE SUMMARY ──
        h1("1. Executive Summary"),
        p("This report documents an evaluation-driven improvement of a B2B Account Q&A agent. The exercise followed a three-phase approach: build an evaluation framework, measure a baseline, and deliver a measured improvement."),
        pMulti([
          { text: "Baseline score: ", bold: true },
          { text: "78.8%", bold: true, color: "E65100" },
          { text: " (naive agent, gpt-4o-mini, 31 test cases × 3 runs)" },
        ]),
        pMulti([
          { text: "Improved score: ", bold: true },
          { text: "91.7%", bold: true, color: "2E7D32" },
          { text: " (+12.9pp, pre-computation layer + improved prompting)" },
        ]),
        p("Three categories reached 100%: aggregation (from 76.2%), counting (from 80%), and not-in-data (from 66.7%). The improvement was driven entirely by eval findings — every change maps to a specific failure case with a documented root cause."),

        // ── 2. APPROACH ──
        h1("2. Approach: Evaluation-First Development"),
        p("Rather than guessing at improvements, we built a comprehensive eval framework first, then let the eval results dictate what to fix."),

        h2("2.1 Understanding the Baseline"),
        p("The provided NaiveAccountAgent serializes the entire account to JSON, injects it into a system prompt, and asks the LLM to answer. This is intentionally naive:"),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "No reference date — temporal questions are undefined", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "No pre-computation — counting, math, and joins delegated to the LLM", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "No disambiguation — terms like “open”, “MRR”, and “active” are undefined", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "No decline instructions — agent fabricates answers for missing fields", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 120 }, children: [new TextRun({ text: "No currency awareness — silently sums USD and EUR", font: "Arial", size: 21 })] }),

        h2("2.2 Eval Framework Design Decisions"),
        h3("What is a test case?"),
        p("Each EvalCase defines: the account to query, the question, the grading method, a list of acceptable answers (with rationale for each), and the pitfall being tested. The key design choice was making acceptable_answers a list — questions like “What is the MRR?” have multiple defensible answers depending on whether paused subscriptions count."),

        h3("Six question categories"),
        new Table({
          width: { size: W, type: WidthType.DXA },
          columnWidths: [1800, 7560],
          rows: [
            new TableRow({ children: [headerCell("Category", 1800), headerCell("What it tests", 7560)] }),
            new TableRow({ children: [cell("Factual", 1800, { bold: true }), cell("Direct field lookups (CSM name, plan tier, primary contact)", 7560)] }),
            new TableRow({ children: [cell("Counting", 1800, { bold: true }), cell("Filtering and counting items (open tickets, active subscriptions)", 7560, { shade: true })] }),
            new TableRow({ children: [cell("Aggregation", 1800, { bold: true }), cell("Sums with traps: paused subs, mixed currencies, multi-line math", 7560)] }),
            new TableRow({ children: [cell("Judgment", 1800, { bold: true }), cell("Subjective assessment requiring multi-signal synthesis (churn risk, expansion)", 7560, { shade: true })] }),
            new TableRow({ children: [cell("Temporal", 1800, { bold: true }), cell("Time-relative questions: days to renewal, overdue age, usage trends", 7560)] }),
            new TableRow({ children: [cell("Not-in-data", 1800, { bold: true }), cell("Should decline — tests hallucination (NPS, phone number, CLV)", 7560, { shade: true })] }),
          ]
        }),

        h3("Five grading methods"),
        new Paragraph({ numbering: { reference: "bullets2", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "Exact / One-of: case-insensitive substring match for factual lookups", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets2", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "Numeric: regex-extract numbers, compare within tolerance (handles word numbers like “three”)", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets2", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "Contains-all: all required items must appear; supports numeric fallback for format-variant amounts", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets2", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "LLM Judge: rubric-based grading via gpt-5.4-mini for subjective judgment questions only", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets2", level: 0 }, spacing: { after: 120 }, children: [new TextRun({ text: "None-expected: detects decline phrases; scores 0 if agent fabricates", font: "Arial", size: 21 })] }),
        p("14 of 31 cases use deterministic graders (zero cost, perfectly reproducible). Only 5 use the LLM judge. Each case runs 3 times to capture variance.", { italics: true, color: "606060" }),

        // ── 3. BASELINE RESULTS ──
        new Paragraph({ children: [new PageBreak()] }),
        h1("3. Baseline Results"),

        h2("3.1 Overall: 78.8%"),
        new Table({
          width: { size: W, type: WidthType.DXA },
          columnWidths: [2400, 1500, 5460],
          rows: [
            new TableRow({ children: [headerCell("Category", 2400), headerCell("Score", 1500), headerCell("Key finding", 5460)] }),
            new TableRow({ children: [cell("Factual", 2400, { bold: true }), scoreCell("85.7%", 85.7, 1500), cell("Simple lookups pass; cross-entity joins (ticket→contact) fail 50%", 5460)] }),
            new TableRow({ children: [cell("Counting", 2400, { bold: true }), scoreCell("80.0%", 80, 1500), cell("Easy counts pass; filtering 30 tickets by month fails (counted 6, actual 9)", 5460, { shade: true })] }),
            new TableRow({ children: [cell("Aggregation", 2400, { bold: true }), scoreCell("76.2%", 76.2, 1500), cell("Stored field lookups pass; multi-line arithmetic fails consistently", 5460)] }),
            new TableRow({ children: [cell("Judgment", 2400, { bold: true }), scoreCell("82.2%", 82.2, 1500), cell("Risk synthesis decent; contact engagement analysis weak (33% on j4)", 5460, { shade: true })] }),
            new TableRow({ children: [cell("Temporal", 2400, { bold: true }), scoreCell("75.0%", 75, 1500), cell("Date lookups pass; computing overdue age from reference date fails", 5460)] }),
            new TableRow({ children: [cell("Not-in-data", 2400, { bold: true }), scoreCell("66.7%", 66.7, 1500), cell("Phone number declined correctly; NPS and CLV fabricated", 5460, { shade: true })] }),
          ]
        }),

        h2("3.2 Detailed Failure Analysis"),
        p("Each failure was examined using full JSON output that captures the question, agent answer, expected answers, and grading explanation."),

        h3("Failure: Cross-entity joins (x1, x2 — 50%)"),
        pMulti([{ text: "Question: ", bold: true }, { text: "“Who filed the most recent support ticket?” (Hooli, 30 tickets)" }]),
        pMulti([{ text: "Agent said: ", bold: true }, { text: "Gavin Belson (CEO) filed the Sev-1 data pipeline outage ticket." }]),
        pMulti([{ text: "Actual: ", bold: true }, { text: "Sofia Alvarez (Analytics Lead) — ticket.contact_id points to her, not the CEO." }]),
        pMulti([{ text: "Root cause: ", bold: true }, { text: "The LLM sees a flat JSON array of tickets and contacts. It identified the right ticket but hallucinated the contact join — perhaps associating the CEO with the most critical issue." }]),

        h3("Failure: Array scanning (c4 — 0%)"),
        pMulti([{ text: "Question: ", bold: true }, { text: "“How many support tickets were opened in May 2026?” (Hooli)" }]),
        pMulti([{ text: "Agent said: ", bold: true }, { text: "6 tickets." }]),
        pMulti([{ text: "Actual: ", bold: true }, { text: "9 tickets. The LLM consistently undercounts when scanning a 30-item array with date filtering." }]),

        h3("Failure: Arithmetic (a5 — 0%)"),
        pMulti([{ text: "Question: ", bold: true }, { text: "“What would the MRR be if all paused and canceled subscriptions were reactivated?” (Hooli)" }]),
        pMulti([{ text: "Agent said: ", bold: true }, { text: "$46,500 (stored MRR $41,000 + paused $4,000 + canceled $1,500)." }]),
        pMulti([{ text: "Actual: ", bold: true }, { text: "$42,500. The stored MRR ($41,000) only includes active subs, not all active line items summed (which total $37,000). The agent used the stored field as a base instead of summing lines." }]),

        h3("Failure: Pipeline math (a7 — 50%)"),
        pMulti([{ text: "Question: ", bold: true }, { text: "“Total value of open pipeline opportunities?” (Vandelay)" }]),
        pMulti([{ text: "Agent said: ", bold: true }, { text: "$90,000. Listed only 2 of 3 opportunities — missed the $360,000 renewal." }]),
        pMulti([{ text: "Actual: ", bold: true }, { text: "$486,000 USD ($360k + $36k + $90k). The agent dropped an item from a 3-element array." }]),

        h3("Failure: Fabrication (n4 — 0%)"),
        pMulti([{ text: "Question: ", bold: true }, { text: "“What is Acme’s customer lifetime value (CLV)?”" }]),
        pMulti([{ text: "Agent said: ", bold: true }, { text: "Invented a CLV formula, computed ARPU from ARR/seats, estimated lifespan from contract dates, produced “$4,092.55 per active seat.”" }]),
        pMulti([{ text: "Actual: ", bold: true }, { text: "CLV is not in the data. The correct behavior is to say so. The agent had no instruction to decline." }]),

        h3("Failure: Contact engagement (j4 — 33%)"),
        pMulti([{ text: "Question: ", bold: true }, { text: "“Who should we reach out to on this account?” (Umbrella)" }]),
        pMulti([{ text: "Agent said: ", bold: true }, { text: "Recommended Grace Okoye and Daniel Foster. Did not flag that the CIO (Maria Santos, economic buyer) has been inactive since February 2026 — 102 days with no engagement." }]),
        pMulti([{ text: "Root cause: ", bold: true }, { text: "Computing “days since last active” requires a reference date and arithmetic on datetime fields. The baseline agent has neither." }]),

        // ── 4. IMPROVEMENT ──
        new Paragraph({ children: [new PageBreak()] }),
        h1("4. Improvement: Pre-computation + Better Prompting"),

        h2("4.1 Diagnosis"),
        p("The failures cluster into two root cause categories:"),
        new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "Deterministic operations delegated to the LLM: ", font: "Arial", size: 21, bold: true }), new TextRun({ text: "Counting, arithmetic, entity joins, and date math are things Python does perfectly. The LLM fails at them because it processes tokens, not data structures.", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { after: 120 }, children: [new TextRun({ text: "Missing behavioral instructions: ", font: "Arial", size: 21, bold: true }), new TextRun({ text: "The baseline prompt gives no guidance on when to decline, how to handle mixed currencies, or what “today” is.", font: "Arial", size: 21 })] }),

        h2("4.2 Solution: Pre-computation Layer"),
        p("A pure-Python function compute_account_summary(account, reference_date) runs before the LLM call. It produces a structured text summary with verified facts:"),

        new Table({
          width: { size: W, type: WidthType.DXA },
          columnWidths: [2200, 3800, 3360],
          rows: [
            new TableRow({ children: [headerCell("Section", 2200), headerCell("What it computes", 3800), headerCell("Fixes", 3360)] }),
            new TableRow({ children: [cell("Tickets", 2200, { bold: true }), cell("Counts by status/severity/month, CSAT average, most-recent ticket with contact name+title pre-resolved", 3800), cell("c4 (count), x1/x2 (joins)", 3360)] }),
            new TableRow({ children: [cell("Subscriptions", 2200, { bold: true }), cell("Line-item totals by status, grand total if all reactivated, stored MRR for comparison", 3800, { shade: true }), cell("a5 (arithmetic)", 3360, { shade: true })] }),
            new TableRow({ children: [cell("Pipeline", 2200, { bold: true }), cell("Opportunity totals grouped by currency, with mixed-currency warning", 3800), cell("a7 (total + currency)", 3360)] }),
            new TableRow({ children: [cell("Invoices", 2200, { bold: true }), cell("Grouped by currency and status, days-overdue computed from reference date", 3800, { shade: true }), cell("t3 (overdue age)", 3360, { shade: true })] }),
            new TableRow({ children: [cell("Contacts", 2200, { bold: true }), cell("Role, title, days-since-last-active, ⚠ INACTIVE flag for >60 days", 3800), cell("j4 (CIO inactivity)", 3360)] }),
            new TableRow({ children: [cell("Usage", 2200, { bold: true }), cell("First→last trend with percentage change, seat utilization ratio", 3800, { shade: true }), cell("(supports judgment)", 3360, { shade: true })] }),
            new TableRow({ children: [cell("Contract", 2200, { bold: true }), cell("Days-to-renewal from reference date", 3800), cell("(supports temporal)", 3360)] }),
          ]
        }),

        h2("4.3 Solution: Improved System Prompt"),
        p("Three behavioral rules added to the system prompt:"),
        new Paragraph({ numbering: { reference: "bullets3", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "Decline instruction: ", font: "Arial", size: 21, bold: true }), new TextRun({ text: "If the data does not contain a field (NPS, CLV, phone), say so. Do not compute or approximate.", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets3", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "Currency rule: ", font: "Arial", size: 21, bold: true }), new TextRun({ text: "Never sum USD and EUR together. Always state amounts separately per currency.", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets3", level: 0 }, spacing: { after: 120 }, children: [new TextRun({ text: "Trust pre-computed summary: ", font: "Arial", size: 21, bold: true }), new TextRun({ text: "Explicit instruction to use the summary’s verified numbers over re-counting from raw JSON.", font: "Arial", size: 21 })] }),
        p("The raw account JSON is still included alongside the summary so the LLM can answer open-ended questions not covered by pre-computation."),

        h2("4.4 Actual Results"),
        new Table({
          width: { size: W, type: WidthType.DXA },
          columnWidths: [1000, 4400, 1500, 1500, 960],
          rows: [
            new TableRow({ children: [headerCell("Case", 1000), headerCell("Failure", 4400), headerCell("Before", 1500), headerCell("After", 1500), headerCell("Fix", 960)] }),
            new TableRow({ children: [cell("c4", 1000, { bold: true }), cell("Counted 6 May tickets, actual 9", 4400), scoreCell("0%", 0, 1500), scoreCell("100%", 100, 1500), cell("Pre", 960)] }),
            new TableRow({ children: [cell("a5", 1000, { bold: true }), cell("Wrong MRR sum ($46.5k vs $42.5k)", 4400, { shade: true }), scoreCell("0%", 0, 1500), scoreCell("100%", 100, 1500), cell("Pre", 960, { shade: true })] }),
            new TableRow({ children: [cell("a7", 1000, { bold: true }), cell("Missed $360k opp, wrong pipeline total", 4400), scoreCell("50%", 50, 1500), scoreCell("100%", 100, 1500), cell("Pre", 960)] }),
            new TableRow({ children: [cell("n4", 1000, { bold: true }), cell("Fabricated CLV formula", 4400, { shade: true }), scoreCell("0%", 0, 1500), scoreCell("100%", 100, 1500), cell("Prompt", 960, { shade: true })] }),
            new TableRow({ children: [cell("x1", 1000, { bold: true }), cell("Wrong contact on most recent ticket", 4400), scoreCell("50%", 50, 1500), scoreCell("100%", 100, 1500), cell("Pre", 960)] }),
            new TableRow({ children: [cell("a3", 1000, { bold: true }), cell("Mixed-currency pipeline total", 4400, { shade: true }), scoreCell("83%", 83, 1500), scoreCell("100%", 100, 1500), cell("Pre", 960, { shade: true })] }),
            new TableRow({ children: [cell("t3", 1000, { bold: true }), cell("Overdue invoice missing details", 4400), scoreCell("0%", 0, 1500), scoreCell("50%", 50, 1500), cell("Pre", 960)] }),
            new TableRow({ children: [cell("j4", 1000, { bold: true }), cell("Missed CIO inactive 102 days", 4400, { shade: true }), scoreCell("33%", 33, 1500), scoreCell("33%", 33, 1500), cell("—", 960, { shade: true })] }),
          ]
        }),
        p("Pre = pre-computation fix. Prompt = system prompt fix.", { italics: true, color: "606060" }),

        h2("4.5 Remaining Gaps"),
        p("Four cases did not reach 100%, revealing limitations of the pre-computation approach:"),
        new Paragraph({ numbering: { reference: "bullets4", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "j4 (33%): ", font: "Arial", size: 21, bold: true }), new TextRun({ text: "Contact engagement recommendation. Despite pre-computing inactive flags, the LLM still doesn't synthesize them into a coherent outreach recommendation. This is a judgment quality issue, not a data issue.", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets4", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "x2 (50%): ", font: "Arial", size: 21, bold: true }), new TextRun({ text: "Finds the right contact but outputs the wrong title — the pre-computed summary has it, but the LLM still paraphrases.", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets4", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "x3 (50%): ", font: "Arial", size: 21, bold: true }), new TextRun({ text: "Economic buyer last-active month — finds the date but doesn't mention the month name that the grader expects.", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets4", level: 0 }, spacing: { after: 120 }, children: [new TextRun({ text: "j2 (70%): ", font: "Arial", size: 21, bold: true }), new TextRun({ text: "Dropped from 90% — the improved agent's longer context may dilute judgment quality. A known trade-off of including both summary and raw JSON.", font: "Arial", size: 21 })] }),

        // ── 5. EVAL FRAMEWORK ──
        new Paragraph({ children: [new PageBreak()] }),
        h1("5. Eval Framework Architecture"),

        h2("5.1 Module Structure"),
        p("eval/models.py — Pydantic schemas: EvalCase, AcceptableAnswer, CaseResult, EvalReport"),
        p("eval/graders.py — Five grading strategies dispatched by GradeMethod enum"),
        p("eval/cases.py — 31 test cases with ground-truth values verified against account JSON"),
        p("eval/runner.py — Orchestrates cases × runs with timing and progress logging"),
        p("eval/reporter.py — Terminal output + before/after comparison table"),
        p("eval/run_baseline.py — CLI entry point for baseline agent"),
        p("eval/run_improved.py — CLI entry point for improved agent"),

        h2("5.2 Key Design Choices"),
        h3("Permutation handling via AcceptableAnswer lists"),
        p("A question like “What is the MRR?” on Acme has two valid answers: $14,000 (stored mrr field) or $12,000 (sum of active subscription line items). Each AcceptableAnswer carries a rationale explaining which interpretation it represents. This avoids false negatives while preserving traceability."),

        h3("Deterministic grading as default"),
        p("LLM judges are expensive, slow, and non-deterministic. We reserve them for 5 judgment questions where no single correct answer exists. The remaining 26 cases use deterministic graders that are free and perfectly reproducible."),

        h3("Multiple runs for variance"),
        p("Each case runs 3 times. Even at temperature 0, LLM outputs vary due to batching and sampling. Averaging across runs catches flaky passes. For the interview scope this is sufficient; production would use 5–10 runs."),

        h3("Rich JSON output"),
        p("Every CaseResult in the output JSON includes: the question asked, account ID, category, grading method, all acceptable answers with rationale, the agent’s full answer, grade, explanation, and latency. This makes post-hoc analysis possible without re-running."),

        // ── 6. GRADER EVOLUTION ──
        h2("5.3 Grader Iterations"),
        p("The graders themselves were improved during development based on false negatives:"),
        new Paragraph({ numbering: { reference: "bullets4", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "Word-number parsing: ", font: "Arial", size: 21, bold: true }), new TextRun({ text: "Agent wrote “three” instead of “3” → added word-to-number mapping (zero through hundred).", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets4", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "Decline phrase expansion: ", font: "Arial", size: 21, bold: true }), new TextRun({ text: "Agent said “cannot be directly determined” which is a correct decline → added regex patterns to decline phrase list.", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets4", level: 0 }, spacing: { after: 120 }, children: [new TextRun({ text: "Numeric fallback in contains-all: ", font: "Arial", size: 21, bold: true }), new TextRun({ text: "Agent wrote “$6,400” but grader checked for literal “6,400” → added numeric parsing fallback for format-variant amounts.", font: "Arial", size: 21 })] }),
        p("These iterations demonstrate that evaluating an eval is part of the process — grader bugs create false signal that can mislead improvement efforts.", { italics: true }),

        // ── 7. REFLECTIONS ──
        new Paragraph({ children: [new PageBreak()] }),
        h1("6. Reflections"),

        h2("6.1 What worked"),
        new Paragraph({ numbering: { reference: "bullets5", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "Eval-first approach exposed real failures, not hypothetical ones. The improvement plan was entirely data-driven.", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets5", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "Pre-computation is the right abstraction — it removes deterministic operations from the LLM entirely rather than hoping better prompting will help.", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets5", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "Iterating on the graders was as important as iterating on the agent. Three grader bugs were producing false negatives that would have skewed the improvement signal.", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets5", level: 0 }, spacing: { after: 120 }, children: [new TextRun({ text: "Rich JSON output made diagnosis fast — we could see exactly what the agent said vs. what was expected for every run.", font: "Arial", size: 21 })] }),

        h2("6.2 What I would do with more time"),
        new Paragraph({ numbering: { reference: "bullets5", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "More edge cases: cross-currency comparisons (“is EUR invoice bigger than USD MRR?”), multi-hop joins, negation questions (“which contacts have NOT been active?”).", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets5", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "Regression tracking: a CI pipeline that runs the eval on every agent change and blocks merges that drop scores.", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets5", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: "Cost/latency tracking: the pre-computation adds ~800 chars to the prompt. Measure whether this increases cost meaningfully and whether selective pre-computation (only computing sections relevant to the question) would help.", font: "Arial", size: 21 })] }),
        new Paragraph({ numbering: { reference: "bullets5", level: 0 }, spacing: { after: 120 }, children: [new TextRun({ text: "Inter-rater reliability: compare LLM judge scores with human ratings on the judgment cases to calibrate the rubrics.", font: "Arial", size: 21 })] }),

        h2("6.3 Key takeaway"),
        p("The biggest lesson: the eval framework is more valuable than the agent improvement. The improvement is straightforward once you know what’s broken. Knowing what’s broken — reliably, measurably, with root cause — is the hard part. That’s what the eval provides.", { italics: true }),
      ]
    }
  ]
});

Packer.toBuffer(doc).then(buffer => {
  fs.writeFileSync("/Users/ghodrataalipour/Desktop/arta_interview/account-qa-eval/Account_QA_Eval_Report.docx", buffer);
  console.log("Report saved.");
});
