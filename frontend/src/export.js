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

function fitText(context, text, maxWidth, startSize, weight = "700") {
  let size = startSize;
  while (size > 18) {
    context.font = `${weight} ${size}px "DM Sans", Arial, sans-serif`;
    if (context.measureText(text).width <= maxWidth) return size;
    size -= 2;
  }
  return size;
}

function billCanvas(bill) {
  const extraCharge = Number(bill.extraCharge || 0);
  const previousDue = Number(bill.previousDue || 0);
  const paidAmount = Number(bill.paidAmount || 0);
  const hasExtra = extraCharge > 0;
  const hasDue = previousDue > 0;
  const hasPartialPaid = paidAmount > 0 && bill.status === "Partially paid";
  const extraRows = (hasDue ? 1 : 0) + (hasExtra ? 1 : 0) + (hasPartialPaid ? 1 : 0);

  const width = 960;
  const height = 1040 + extraRows * 84;
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");

  ctx.fillStyle = "#f2f2ec";
  ctx.fillRect(0, 0, width, height);

  const cardX = 36;
  const cardY = 36;
  const cardW = width - 72;
  const cardH = height - 72;
  roundedRect(ctx, cardX, cardY, cardW, cardH, 28, "#ffffff", "#e3e3da");

  ctx.fillStyle = "#e45042";
  ctx.beginPath();
  ctx.roundRect(cardX, cardY, cardW, 14, [28, 28, 0, 0]);
  ctx.fill();

  const left = 84;
  const right = width - 84;

  // Brand + Bill Ref row
  roundedRect(ctx, left, 84, 54, 54, 14, "#e45042");
  ctx.fillStyle = "#ffffff";
  ctx.beginPath();
  ctx.moveTo(left + 31, 95); ctx.lineTo(left + 15, 117); ctx.lineTo(left + 26, 117);
  ctx.lineTo(left + 22, 130); ctx.lineTo(left + 39, 108); ctx.lineTo(left + 28, 108);
  ctx.closePath();
  ctx.fill();

  ctx.fillStyle = "#1d1e1a";
  ctx.font = '800 34px "Manrope", Arial, sans-serif';
  ctx.fillText("metermate", left + 70, 120);

  ctx.textAlign = "right";
  ctx.fillStyle = "#7c7d75";
  ctx.font = '700 16px "DM Sans", Arial, sans-serif';
  ctx.fillText(`BILL #MM-${String(bill.id).slice(-6).toUpperCase()}`, right, 104);
  const statusColor = bill.status === "Paid" ? "#2d7a5f" : "#b26a11";
  ctx.fillStyle = statusColor;
  ctx.font = '800 18px "DM Sans", Arial, sans-serif';
  ctx.fillText(String(bill.status || "Outstanding").toUpperCase(), right, 132);
  ctx.textAlign = "left";

  ctx.strokeStyle = "#e9e9e1";
  ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(left, 162); ctx.lineTo(right, 162); ctx.stroke();

  // Shop / Tenant Name + Date row (matching sketch header)
  ctx.fillStyle = "#7c7d75";
  ctx.font = '700 16px "DM Sans", Arial, sans-serif';
  ctx.fillText("SHOP / TENANT", left, 206);
  ctx.textAlign = "right";
  ctx.fillText("DATE", right, 206);
  ctx.textAlign = "left";

  const tenantSize = fitText(ctx, bill.tenantName, 500, 38, "800");
  ctx.fillStyle = "#1d1e1a";
  ctx.font = `800 ${tenantSize}px "Manrope", Arial, sans-serif`;
  ctx.fillText(bill.tenantName, left, 250);

  ctx.textAlign = "right";
  ctx.font = '700 30px "Manrope", Arial, sans-serif';
  ctx.fillText(dateLabel(bill.date), right, 248);
  ctx.textAlign = "left";

  ctx.fillStyle = "#6c6d65";
  ctx.font = '500 21px "DM Sans", Arial, sans-serif';
  ctx.fillText(`${bill.propertyName}${bill.unit ? ` · ${bill.unit}` : ""}`, left, 286);

  // Latest - Previous = Unit left box (matching sketch subtraction block)
  const meterY = 324;
  roundedRect(ctx, left, meterY, right - left, 224, 18, "#f7f7f2", "#e5e5dc");

  ctx.fillStyle = "#5f6058";
  ctx.font = '600 24px "DM Sans", Arial, sans-serif';
  ctx.fillText("Latest reading", left + 28, meterY + 56);
  ctx.textAlign = "right";
  ctx.fillStyle = "#1d1e1a";
  ctx.font = '700 28px "Manrope", Arial, sans-serif';
  ctx.fillText(`${number(bill.present)} units`, right - 28, meterY + 56);

  ctx.textAlign = "left";
  ctx.fillStyle = "#5f6058";
  ctx.font = '600 24px "DM Sans", Arial, sans-serif';
  ctx.fillText("− Previous reading", left + 28, meterY + 110);
  ctx.textAlign = "right";
  ctx.fillStyle = "#1d1e1a";
  ctx.font = '700 28px "Manrope", Arial, sans-serif';
  ctx.fillText(`${number(bill.previous)} units`, right - 28, meterY + 110);

  ctx.strokeStyle = "#d4d4ca";
  ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(left + 28, meterY + 138); ctx.lineTo(right - 28, meterY + 138); ctx.stroke();

  ctx.textAlign = "left";
  ctx.fillStyle = "#e45042";
  ctx.font = '800 26px "Manrope", Arial, sans-serif';
  ctx.fillText("Units used", left + 28, meterY + 190);
  ctx.textAlign = "right";
  ctx.fillStyle = "#1d1e1a";
  ctx.font = '800 34px "Manrope", Arial, sans-serif';
  ctx.fillText(`${number(bill.units)} units`, right - 28, meterY + 190);
  ctx.textAlign = "left";

  // Calculation rows: Unit left * rate + Add-on / Previous due
  let rowY = meterY + 284;
  ctx.fillStyle = "#7c7d75";
  ctx.font = '700 16px "DM Sans", Arial, sans-serif';
  ctx.fillText("BILL CALCULATION", left, rowY - 22);

  const drawChargeRow = (title, sub, amount) => {
    ctx.fillStyle = "#1d1e1a";
    ctx.font = '600 25px "DM Sans", Arial, sans-serif';
    ctx.fillText(title, left, rowY + 28);
    if (sub) {
      ctx.fillStyle = "#6c6d65";
      ctx.font = '500 19px "DM Sans", Arial, sans-serif';
      ctx.fillText(sub, left, rowY + 56);
    }
    ctx.textAlign = "right";
    ctx.fillStyle = "#1d1e1a";
    ctx.font = '700 28px "Manrope", Arial, sans-serif';
    ctx.fillText(money(amount), right, rowY + 34);
    ctx.textAlign = "left";
    rowY += 84;
    ctx.strokeStyle = "#ecece4";
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(left, rowY - 12); ctx.lineTo(right, rowY - 12); ctx.stroke();
  };

  drawChargeRow(
    "Electricity charge",
    `${number(bill.units)} units × ${money(bill.rate)} / unit`,
    bill.energyCharge
  );

  if (hasDue) {
    drawChargeRow("+ Previous due", "Pending unpaid balance", previousDue);
  }

  if (hasExtra) {
    drawChargeRow(
      "+ Add-on charge",
      bill.extraChargeNote ? bill.extraChargeNote : "Penalty / extra charge",
      extraCharge
    );
  }

  if (hasPartialPaid) {
    drawChargeRow("− Paid so far", "Partial payment received", paidAmount);
  }

  // Total Amount box
  const remaining = hasPartialPaid ? Math.max(0, Number(bill.total || 0) - paidAmount) : Number(bill.total || 0);
  const totalY = rowY + 24;
  roundedRect(ctx, left, totalY, right - left, 130, 20, "#1d1e1a");
  ctx.fillStyle = "#b8b9b0";
  ctx.font = '700 20px "DM Sans", Arial, sans-serif';
  ctx.fillText(hasPartialPaid ? "BALANCE DUE" : "TOTAL AMOUNT", left + 30, totalY + 54);
  ctx.fillStyle = "#8d8e86";
  ctx.font = '500 18px "DM Sans", Arial, sans-serif';
  ctx.fillText(
    bill.status === "Paid" ? "Paid in full" : hasPartialPaid ? `Out of ${money(bill.total)} total` : "Payable amount",
    left + 30,
    totalY + 90
  );

  ctx.textAlign = "right";
  ctx.fillStyle = "#ffffff";
  ctx.font = '800 48px "Manrope", Arial, sans-serif';
  ctx.fillText(money(remaining), right - 30, totalY + 84);
  ctx.textAlign = "left";

  ctx.fillStyle = "#85867e";
  ctx.font = '500 18px "DM Sans", Arial, sans-serif';
  ctx.fillText("Generated with MeterMate · Simple bills. Clear numbers.", left, height - 72);

  return canvas;
}

function downloadBlob(blob, name) {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url; anchor.download = name;
  document.body.append(anchor); anchor.click(); anchor.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1500);
}

function pdfFromJpeg(jpeg, imgWidth, imgHeight) {
  const pdfW = 595;
  const pdfH = Math.round((imgHeight / imgWidth) * pdfW);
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
  object(3, `<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${pdfW} ${pdfH}] /Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>`);
  offsets[4] = length;
  add(`4 0 obj\n<< /Type /XObject /Subtype /Image /Width ${imgWidth} /Height ${imgHeight} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${jpeg.length} >>\nstream\n`);
  add(jpeg); add("\nendstream\nendobj\n");
  const stream = `q\n${pdfW} 0 0 ${pdfH} 0 0 cm\n/Im0 Do\nQ\n`;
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
      downloadBlob(pdfFromJpeg(bytes, canvas.width, canvas.height), `${name}.pdf`); resolve();
    } catch (error) { reject(error); }
  }, "image/jpeg", 0.92));
}
