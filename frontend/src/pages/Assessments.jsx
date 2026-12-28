import { useEffect, useRef, useState } from "react";
import { ClipboardList, FileText, KeyRound, X } from "lucide-react";
import { api, apiUrl } from "../api";

const SECTIONS = [
  ["domain_pictures", "Domain picture identification"],
  ["domain_practical", "Domain practical"],
  ["domain_desc", "Part A written"],
  ["domain_mcq", "Domain MCQs"],
  ["soft", "Soft skills"],
  ["it_pictures", "IT picture identification"],
  ["it_true_false", "IT true or false"],
  ["it_practical", "IT practical"],
  ["it", "IT skills"],
  ["ent", "Entrepreneurship"],
  ["eng", "English"],
];

const PICTURE_SECTIONS = new Set(["domain_pictures", "it_pictures"]);
const PRACTICAL_PAPERS = new Set(["monthly-1", "monthly-2", "monthly-3", "prefinal"]);
const WRITTEN_SECTIONS = new Set(["domain_desc", "domain_practical", "it_practical"]);

function pictureName(item) {
  const index = "ABCD".indexOf(item.answer);
  return item.options?.[index] || "";
}

const PRACTICAL_SHEETS = {
  "monthly-1": {
    domain: {
      note: "The domain practical is the same task for every candidate. Write what you saw in the table.",
      headers: ["Observation", "What you saw"],
      rows: [
        ["Length of the lead", ""],
        ["Colour order at end A", ""],
        ["Colour order at end B", ""],
        ["LAN tester, pins 1 to 8", ""],
        ["Fault, if any", ""],
      ],
    },
    it: [
      {
        note: "Word application. Use the names, course, fee and duration on your own practical paper.",
        headers: ["Name", "Course", "Fee", "Duration"],
        rows: [["", "", "", ""]],
      },
    ],
  },
  "monthly-2": {
    domain: {
      note: "The domain practical is the same task for every candidate. Write what you saw in the table.",
      headers: ["Observation", "What you saw"],
      rows: [
        ["ONT lights", ""],
        ["Router WAN light", ""],
        ["Download Mbps", ""],
        ["Upload Mbps", ""],
        ["Reason, if a reading was not taken", ""],
      ],
    },
    it: [
      {
        note: "Excel stationery sales. Use the five item rows and figures on your own practical paper.",
        headers: ["Item", "Qty", "Rate", "Value"],
        rows: [["Notebook", "", "", ""], ["Pen box", "", "", ""], ["Folder", "", "", ""], ["Marker set", "", "", ""], ["Drawing book", "", "", ""]],
      },
    ],
  },
  "monthly-3": {
    it: [
      {
        note: "The IT practical is a different table. Each candidate fills the PowerPoint lines separately.",
        headers: ["PowerPoint slide", "Write here"],
        rows: [
          ["General topic and group number", ""],
          ["Picture", ""],
          ["Activity, Time and Goal table", ""],
        ],
      },
    ],
  },
  prefinal: {
    domain: {
      note: "The domain practical is the same task for every candidate. Write what you found in the table.",
      headers: ["Check", "What you found"],
      rows: [
        ["Power and adapters", ""],
        ["ONT lights", ""],
        ["Router WAN light", ""],
        ["LAN tester", ""],
        ["Wi-Fi name and device joined", ""],
        ["Fault found", ""],
        ["Sentence for the customer", ""],
      ],
    },
    it: [
      {
        note: "Excel community survey and Word mail merge. Use the names and house counts on your practical paper.",
        headers: ["Excel and Word task", "Your work"],
        rows: [["Survey layout and figures", ""], ["SUM formula", ""], ["Frozen header", ""], ["Mail merge letter", ""]],
      },
      {
        note: "PowerPoint: your learning and computer skills.",
        headers: ["Presentation task", "Your work"],
        rows: [["At least 10 slides", ""], ["Slide Master and footer", ""], ["Speaker note", ""], ["Hyperlink to Thank you", ""]],
      },
    ],
  },
};

function BlankTable({ headers, rows }) {
  return (
    <table className="mt-3 w-full border-collapse text-sm text-ink">
      <thead>
        <tr>
          {headers.map((header) => (
            <th key={header} className="border border-slate-400 bg-sky-100 px-2 py-1 text-left font-semibold">
              {header}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={row[0]}>
            {headers.map((_, column) => (
              <td key={column} className="border border-slate-400 px-2 py-2">
                {row[column] || " "}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

function PictureBoard({ items, marksEach, hints = [], showAnswers = true }) {
  const letters = "ABCD";
  const names = items.map(pictureName);
  const correct = names.length > 2 ? [...names.slice(2), ...names.slice(0, 2)] : [...names].reverse();
  const extra = hints.filter((hint) => !names.includes(hint));
  const bank = [];
  for (let index = 0; index < Math.max(correct.length, extra.length); index += 1) {
    if (extra[index]) bank.push(extra[index]);
    if (correct[index]) bank.push(correct[index]);
  }
  const total = items.length * marksEach;
  return (
    <div className="mt-3 rounded-xl border border-line bg-white p-3">
      <p className="text-sm font-semibold text-ink">
        Identify the pictures. Write the name only ({items.length} x {marksEach} = {total} marks)
      </p>
      <p className="mt-1 text-sm text-ink">Word bank: {bank.join(", ")}</p>
      <div className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-4">
        {items.map((item, index) => (
          <div key={item.image} className="rounded-lg border border-line p-2 text-center">
            <p className="text-sm font-semibold text-ink">{letters[index]}</p>
            <img
              src={apiUrl(`/api/assessments/figures/${item.image}?v=3`)}
              alt=""
              className="mx-auto mt-1 h-20 w-full object-contain"
            />
            <p className={showAnswers ? "mt-2 text-xs font-semibold text-emerald-800" : "mt-2 text-xs text-ink"}>
              {letters[index]}: {showAnswers ? pictureName(item) : "________"}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}

export default function Assessments() {
  const [papers, setPapers] = useState([]);
  const [centreLabel, setCentreLabel] = useState("Assessment papers");
  const [error, setError] = useState("");
  const [view, setView] = useState(null);
  const [reader, setReader] = useState(null);
  const sheetRef = useRef(null);
  const paperRef = useRef(null);

  useEffect(() => {
    if (reader) sheetRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }, [reader]);

  useEffect(() => {
    if (view) paperRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }, [view]);

  useEffect(() => {
    api("/api/assessments")
      .then((data) => {
        const list = data.papers || [];
        setPapers(list);
        const trade = list[0]?.trade;
        if (data.centre) setCentreLabel(trade ? `${data.centre} ${trade}` : data.centre);
      })
      .catch((err) => setError(err.message));
  }, []);

  function openReader(paper, showAnswers) {
    setError("");
    setView(null);
    api(`/api/assessments/${paper.slug}/questions`)
      .then((row) => setReader({ slug: paper.slug, title: paper.title, row, showAnswers }))
      .catch((err) => setError(err.message));
  }

  const fileUrl = view
    ? `${apiUrl(`/api/assessments/${view.slug}?kind=${view.kind}${view.stamp ? `&v=${view.stamp}` : ""}`)}#navpanes=0&view=FitH`
    : "";

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-ink">Assessments</h1>
        <p className="mt-1 text-sm text-ink-soft">
          {centreLabel}. Read the questions and answers here, or open the printed sheet.
        </p>
      </div>
      {error && <p className="rounded-xl bg-rose-50 px-4 py-3 text-sm text-rose-700">{error}</p>}
      <div className="grid gap-3">
        {papers.map((paper) => (
          <article key={paper.slug} className="rounded-2xl border border-line bg-white p-4 shadow-card">
            <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
              <div className="min-w-0">
                <p className="flex items-center gap-2 font-semibold text-ink">
                  <ClipboardList size={16} className="text-brand-700" />
                  {paper.title}
                </p>
                <p className="mt-1 truncate text-sm text-ink-soft">{paper.topic}</p>
              </div>
              <div className="flex flex-wrap gap-2 lg:shrink-0 lg:flex-nowrap">
                <button
                  type="button"
                  onClick={() => openReader(paper, true)}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-brand-600 px-3 py-2 text-sm font-semibold text-white hover:bg-brand-700"
                >
                  <ClipboardList size={15} /> Questions and answers
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setReader(null);
                    setView({ slug: paper.slug, kind: "paper", title: paper.title, stamp: Date.now() });
                  }}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-line px-3 py-2 text-sm font-semibold text-ink"
                >
                  <FileText size={15} /> Question paper
                </button>
                {PRACTICAL_PAPERS.has(paper.slug) && paper.practical_ready && (
                  <a
                    href={apiUrl(`/api/assessments/practical/download?kind=practical-pdf-all&test=${paper.slug}`)}
                    target="_blank"
                    rel="noreferrer"
                    onClick={(event) => {
                      event.preventDefault();
                      const url = apiUrl(
                        `/api/assessments/practical/download?kind=practical-pdf-all&test=${paper.slug}&t=${Date.now()}`
                      );
                      window.open(url, "_blank", "noreferrer");
                    }}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-line px-3 py-2 text-sm font-semibold text-ink"
                  >
                    <ClipboardList size={15} /> Practical
                  </a>
                )}
                <button
                  type="button"
                  onClick={() => setView({ slug: paper.slug, kind: "key", title: paper.title, stamp: Date.now() })}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-line px-3 py-2 text-sm font-semibold text-ink"
                >
                  <KeyRound size={15} /> Answer key
                </button>
              </div>
            </div>
            {reader?.slug === paper.slug && (
        <div ref={sheetRef} className="mt-4 scroll-mt-24 border-t border-line pt-4">
          <div className="flex items-start justify-between gap-3">
            <div>
              <p className="text-sm text-ink-soft">
                {reader.showAnswers
                  ? "Same question paper. Answers are marked in green."
                  : "Same question paper. The domain practical and the IT practical are on this sheet."}
              </p>
              {(reader.row.it_true_false || []).length > 0 && (
                <p className="mt-2 text-sm text-ink">
                  You have received this question sheet. The sheet consists of the parts below. Follow the instructions. The IT part is different.
                </p>
              )}
            </div>
            <button type="button" onClick={() => setReader(null)} className="text-ink-soft" aria-label="Close questions">
              <X size={18} />
            </button>
          </div>
          <div className="mt-4 space-y-6">
            {SECTIONS.filter(([id]) => (reader.row[id] || []).length).map(([id, label]) => (
              <div key={id}>
                <h3 className="text-sm font-semibold text-brand-800">{label}</h3>
                {PICTURE_SECTIONS.has(id) ? (
                  <PictureBoard
                    items={reader.row[id]}
                    marksEach={
                      id === "domain_pictures"
                        ? 5
                        : reader.slug === "prefinal"
                          ? 2.5
                          : reader.slug === "monthly-1" || reader.slug === "monthly-2"
                            ? 1
                            : 2
                    }
                    hints={id === "domain_pictures" ? reader.row.domain_picture_hints : reader.row.it_picture_hints}
                    showAnswers={reader.showAnswers}
                  />
                ) : id === "it_true_false" ? (
                  <ol className="mt-3 space-y-2">
                    {reader.row[id].map((item, index) => (
                      <li key={index} className="rounded-xl bg-brand-50 px-3 py-2 text-sm text-ink">
                        {index + 1}. {item.question}{" "}
                        {reader.showAnswers ? (
                          <span className="font-semibold text-emerald-800">{item.answer}</span>
                        ) : (
                          <span>( ____ )</span>
                        )}
                      </li>
                    ))}
                  </ol>
                ) : (
                <ol className="mt-3 space-y-4">
                  {reader.row[id].map((item, index) => (
                    <li key={`${id}-${index}`} className="rounded-xl bg-brand-50 px-3 py-3">
                      <p className="text-sm font-medium text-ink">
                        {index + 1}. {item.question}
                      </p>
                      {id === "domain_practical" && item.observations?.length > 0 && (
                        <BlankTable
                          headers={["Check", "What you found"]}
                          rows={item.observations.map((label) => [label, ""])}
                        />
                      )}
                      {WRITTEN_SECTIONS.has(id) && (item.steps || []).length > 0 && (
                        <ol className="mt-2 list-decimal space-y-1 pl-5 text-sm text-ink">
                          {item.steps.map((step, stepIndex) => (
                            <li key={stepIndex}>{step}</li>
                          ))}
                        </ol>
                      )}
                      {id === "domain_practical" && !item.observations?.length && PRACTICAL_SHEETS[reader.slug]?.domain && (
                        <div className="mt-3">
                          <p className="text-sm text-ink">{PRACTICAL_SHEETS[reader.slug].domain.note}</p>
                          <BlankTable
                            headers={PRACTICAL_SHEETS[reader.slug].domain.headers}
                            rows={PRACTICAL_SHEETS[reader.slug].domain.rows}
                          />
                        </div>
                      )}
                      {id === "it_practical" && PRACTICAL_SHEETS[reader.slug]?.it?.[index] && (
                        <div className="mt-3">
                          {PRACTICAL_SHEETS[reader.slug].it[index].note && (
                            <p className="text-sm text-ink">{PRACTICAL_SHEETS[reader.slug].it[index].note}</p>
                          )}
                          <BlankTable
                            headers={PRACTICAL_SHEETS[reader.slug].it[index].headers}
                            rows={PRACTICAL_SHEETS[reader.slug].it[index].rows}
                          />
                        </div>
                      )}
                      {WRITTEN_SECTIONS.has(id) ? (
                        reader.showAnswers && (
                        <div className="mt-2 text-sm text-ink">
                          <p className="font-semibold text-emerald-800">Answer points</p>
                          <ul className="mt-1 list-disc space-y-1 pl-5">
                            {(item.points || []).map((point, pointIndex) => (
                              <li key={pointIndex}>{point}</li>
                            ))}
                          </ul>
                        </div>
                        )
                      ) : (
                        <ul className="mt-2 grid gap-1 sm:grid-cols-2">
                          {item.options.map((option, optionIndex) => {
                            const letter = "ABCD"[optionIndex];
                            const correct = reader.showAnswers && item.answer === letter;
                            return (
                              <li
                                key={letter}
                                className={
                                  correct
                                    ? "rounded-lg bg-emerald-100 px-2 py-1 text-sm font-semibold text-emerald-900"
                                    : "px-2 py-1 text-sm text-ink"
                                }
                              >
                                {letter}) {option}
                                {correct ? " — answer" : ""}
                              </li>
                            );
                          })}
                        </ul>
                      )}
                    </li>
                  ))}
                </ol>
                )}
              </div>
            ))}
          </div>
        </div>
            )}
          </article>
        ))}
      </div>

      {view && (
        <section ref={paperRef} className="scroll-mt-24 overflow-hidden rounded-2xl border border-line bg-white shadow-card">
          <div className="flex items-center justify-between gap-3 border-b border-line px-4 py-3">
            <p className="text-sm font-semibold text-ink">
              {view.title} · {view.kind === "key" ? "Answer key" : "Question paper"}
            </p>
            <a href={fileUrl} target="_blank" rel="noreferrer" className="text-sm font-semibold text-brand-700">
              Open in a new tab
            </a>
          </div>
          <iframe title={view.title} src={fileUrl} className="h-[80vh] w-full bg-slate-100" />
        </section>
      )}
    </div>
  );
}
