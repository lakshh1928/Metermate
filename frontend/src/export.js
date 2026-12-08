const money = (value) => new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 2 }).format(Number(value) || 0);
const number = (value) => new Intl.NumberFormat("en-IN", { maximumFractionDigits: 2 }).format(Number(value) || 0);
const dateLabel = (value) => {
  if (!value) return "—";
  const date = new Date(`${value}T00:00:00`);
  return Number.isNaN(date.getTime()) ? "—" : date.toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" });
};

function roundedRect(context, x, y, width, height, radius, fill, stroke) {
  context.beginPath();
  context.roundRect(x, y, width, height, radius);
  if (fill) { context.fillStyle = fill; context.fill(); }
  if (stroke) { context.strokeStyle = stroke; context.stroke(); }
}

function billCanvas(bill) {
  const canvas = document.createElement("canvas");
  canvas.width = 1240;
  canvas.height = 1754;
  const context = canvas.getContext("2d");
  context.fillStyle = "#f5f5f1";
  context.fillRect(0, 0, canvas.width, canvas.height);
  roundedRect(context, 55, 55, 1130, 1644, 26, "#fff", "#e7e7e0");
  context.fillStyle = "#e45042";
  context.fillRect(55, 55, 1130, 11);
  const left = 118;
  const right = 1120;
  context.fillStyle = "#e45042";
  roundedRect(context, left, 115, 58, 58, 15, "#e45042");
  context.fillStyle = "#fff";
  context.beginPath();
  context.moveTo(151, 125); context.lineTo(133, 151); context.lineTo(145, 151);
  context.lineTo(141, 164); context.lineTo(159, 139); context.lineTo(147, 139);
  context.closePath(); context.fill();
  context.fillStyle = "#22231f";
  context.font = "800 39px Arial, sans-serif";
  context.fillText("metermate", 193, 153);
  context.fillStyle = "#92938c";
  context.font = "600 15px Arial, sans-serif";
  context.fillText("PROPERTY UTILITIES", 194, 177);
  context.textAlign = "right";
  context.font = "700 13px Arial, sans-serif";
  context.fillText("BILL REFERENCE", right, 131);
  context.fillStyle = "#2a2b26";
  context.font = "700 20px Arial, sans-serif";
  context.fillText(`MM-${String(bill.id).slice(-8).toUpperCase()}`, right, 160);
  context.textAlign = "left";
  context.strokeStyle = "#e9e9e3";
  context.beginPath(); context.moveTo(left, 207); context.lineTo(right, 207); context.stroke();
  context.fillStyle = "#e45042";
  context.font = "700 14px Arial, sans-serif";
  context.fillText("ELECTRICITY BILL", left, 260);
  context.fillStyle = "#20211d";
  context.font = "800 35px Arial, sans-serif";
  context.fillText("Electricity statement", left, 309);
  context.fillStyle = "#85867e";
  context.font = "400 18px Arial, sans-serif";
  context.fillText(`${bill.propertyName}${bill.unit ? ` · ${bill.unit}` : ""}`, left, 345);
  context.textAlign = "right";
  context.fillStyle = "#999a92";
  context.font = "700 13px Arial, sans-serif";
  context.fillText("BILL TO", right, 277);
  context.fillStyle = "#262722";
  context.font = "700 21px Arial, sans-serif";
  context.fillText(bill.tenantName, right, 310);
  context.textAlign = "left";
  const boxY = 396;
  const boxW = (right - left - 24) / 3;
  const readings = [["BILL DATE", dateLabel(bill.date)], ["PRESENT READING", `${number(bill.present)} units`], ["PREVIOUS READING", `${number(bill.previous)} units`]];
  readings.forEach(([label, value], index) => {
    const x = left + index * (boxW + 12);
    roundedRect(context, x, boxY, boxW, 105, 10, "#f7f7f3");
    context.fillStyle = "#85867e"; context.font = "700 13px Arial, sans-serif"; context.fillText(label, x + 16, boxY + 34);
    context.fillStyle = "#262722"; context.font = "700 22px Arial, sans-serif"; context.fillText(value, x + 16, boxY + 72);
  });
  context.fillStyle = "#888980"; context.font = "700 13px Arial, sans-serif"; context.fillText("CHARGE DETAILS", left + 8, 572);
  context.textAlign = "right"; context.fillText("CALCULATION", 895, 572); context.fillText("AMOUNT", right - 8, 572); context.textAlign = "left";
  context.fillStyle = "#fbfbf9"; context.fillRect(left, 594, right - left, 58);
  context.fillStyle = "#33342e"; context.font = "600 17px Arial, sans-serif"; context.fillText("Electricity consumed", left + 14, 629);
  context.textAlign = "right"; context.fillText(`${number(bill.units)} units × ${money(bill.rate)} / unit`, 895, 629);
  context.font = "700 17px Arial, sans-serif"; context.fillText(money(bill.energyCharge), right - 14, 629); context.textAlign = "left";
  context.strokeStyle = "#ededeb"; context.beginPath(); context.moveTo(left, 653); context.lineTo(right, 653); context.stroke();
  context.fillStyle = "#33342e"; context.font = "500 17px Arial, sans-serif"; context.fillText("Previous due", left + 14, 697);
  context.textAlign = "right"; context.fillStyle = "#66675f"; context.font = "500 16px Arial, sans-serif"; context.fillText("Outstanding balance", 895, 697);
  context.fillStyle = "#33342e"; context.font = "600 17px Arial, sans-serif"; context.fillText(money(bill.previousDue), right - 14, 697); context.textAlign = "left";
  context.strokeStyle = "#deded7"; context.beginPath(); context.moveTo(left, 733); context.lineTo(right, 733); context.stroke();
  context.fillStyle = "#85867e"; context.font = "500 16px Arial, sans-serif"; context.fillText("TOTAL UNITS CONSUMED", left, 786);
  context.textAlign = "right"; context.fillStyle = "#33342e"; context.font = "700 19px Arial, sans-serif"; context.fillText(`${number(bill.units)} units`, right, 786); context.textAlign = "left";
  roundedRect(context, 660, 827, right - 660, 110, 12, "#1d1e1a");
  context.fillStyle = "#bfc0b8"; context.font = "500 16px Arial, sans-serif"; context.fillText("TOTAL PAYABLE", 691, 871);
  context.fillStyle = "#fff"; context.font = "800 34px Arial, sans-serif"; context.textAlign = "right"; context.fillText(money(bill.total), right - 27, 898); context.textAlign = "left";
  context.strokeStyle = "#e8e8e2"; context.setLineDash([7, 6]); context.beginPath(); context.moveTo(left, 1001); context.lineTo(right, 1001); context.stroke(); context.setLineDash([]);
  context.fillStyle = "#262722"; context.font = "700 19px Arial, sans-serif"; context.fillText(bill.status === "Paid" ? "Payment recorded" : "Thanks for taking care of this bill.", left, 1050);
  context.fillStyle = "#85867e"; context.font = "400 15px Arial, sans-serif"; context.fillText("Questions about the reading? Please contact your landlord.", left, 1081);
  context.fillStyle = "#999a92"; context.font = "400 13px Arial, sans-serif"; context.fillText("Generated with MeterMate · Simple bills. Clear numbers.", left, 1628);
  return canvas;
}

function downloadBlob(blob, name) {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url; anchor.download = name;
  document.body.append(anchor); anchor.click(); anchor.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1500);
}

function pdfFromJpeg(jpeg) {
  const encoder = new TextEncoder();
  const chunks = [];
  let length = 0;
  const offsets = [0];
  const add = (part) => {
    const bytes = typeof part === "string" ? encoder.encode(part) : part;
    chunks.push(bytes); length += bytes.length;
  };
  add("%PDF-1.4\n%MeterMate\n");
  const object = (id, content) => { offsets[id] = length; add(`${id} 0 obj\n`); add(content); add("\nendobj\n"); };
  object(1, "<< /Type /Catalog /Pages 2 0 R >>");
  object(2, "<< /Type /Pages /Kids [3 0 R] /Count 1 >>");
  object(3, "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>");
  offsets[4] = length;
  add(`4 0 obj\n<< /Type /XObject /Subtype /Image /Width 1240 /Height 1754 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${jpeg.length} >>\nstream\n`);
  add(jpeg); add("\nendstream\nendobj\n");
  const stream = "q\n595 0 0 842 0 0 cm\n/Im0 Do\nQ\n";
  object(5, `<< /Length ${encoder.encode(stream).length} >>\nstream\n${stream}endstream`);
  const xref = length; add("xref\n0 6\n0000000000 65535 f \n");
  for (let index = 1; index <= 5; index += 1) add(`${String(offsets[index]).padStart(10, "0")} 00000 n \n`);
  add(`trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF`);
  return new Blob(chunks, { type: "application/pdf" });
}

export function exportBill(bill, format) {
  const canvas = billCanvas(bill);
  const slug = bill.tenantName.trim().toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "tenant";
  const name = `electricity-bill-${slug}-${bill.date}`;
  if (format === "png") {
    return new Promise((resolve, reject) => canvas.toBlob((blob) => {
      if (!blob) return reject(new Error("Could not create the bill image."));
      downloadBlob(blob, `${name}.png`); resolve();
    }, "image/png"));
  }
  return new Promise((resolve, reject) => canvas.toBlob(async (blob) => {
    if (!blob) return reject(new Error("Could not create the PDF image."));
    try {
      const base64 = canvas.toDataURL("image/jpeg", 0.92).split(",")[1];
      const binary = atob(base64);
      const bytes = new Uint8Array(binary.length);
      for (let index = 0; index < binary.length; index += 1) bytes[index] = binary.charCodeAt(index);
      downloadBlob(pdfFromJpeg(bytes), `${name}.pdf`); resolve();
    } catch (error) { reject(error); }
  }, "image/jpeg", 0.92));
}
