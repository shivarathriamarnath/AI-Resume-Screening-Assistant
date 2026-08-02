import jsPDF from "jspdf";

export function downloadReportPdf(results) {
  const doc = new jsPDF();
  const pageWidth = doc.internal.pageSize.getWidth();
  let y = 15;

  const addLine = (text, opts = {}) => {
    const { size = 11, bold = false, gap = 6 } = opts;
    doc.setFontSize(size);
    doc.setFont(undefined, bold ? "bold" : "normal");
    const lines = doc.splitTextToSize(text, pageWidth - 20);
    lines.forEach((line) => {
      if (y > 280) {
        doc.addPage();
        y = 15;
      }
      doc.text(line, 10, y);
      y += gap;
    });
  };

  addLine("AI Resume Screening Report", { size: 16, bold: true, gap: 10 });

  results.forEach((r, idx) => {
    const d = r.result;
    if (idx > 0) {
      doc.addPage();
      y = 15;
    }
    addLine(`${d.candidate_name || r.filename} (${r.filename})`, { size: 14, bold: true, gap: 8 });
    addLine(`Match Score: ${d.match_score}/100`, { bold: true });
    addLine(`Matched Skills: ${(d.matched_skills || []).join(", ") || "None"}`);
    addLine(`Strengths:`, { bold: true });
    (d.strengths || []).forEach((s) => addLine(`- ${s}`));
    addLine(`Missing Skills: ${(d.missing_skills || []).join(", ") || "None"}`);
    addLine(`Interview Questions:`, { bold: true });
    (d.interview_questions || []).forEach((q, i) => addLine(`${i + 1}. ${q}`));
    addLine(`Hiring Recommendation:`, { bold: true });
    addLine(d.hiring_recommendation || "");
    addLine(`Role Recommendations: ${(d.role_recommendations || []).join(", ") || "None"}`);
    addLine(`Training Recommendations:`, { bold: true });
    (d.training_recommendations || []).forEach((t) => addLine(`- ${t}`));
  });

  doc.save("resume-screening-report.pdf");
}
