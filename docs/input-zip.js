// Make a small, uncompressed ZIP in the browser so the guide stores each PNG only once.
(() => {
  "use strict";
  const crc = new Uint32Array(256).map((_, i) => {
    let n = i;
    for (let b = 0; b < 8; b++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1;
    return n >>> 0;
  });
  const encoder = new TextEncoder();
  function header(length, values) {
    const data = new DataView(new ArrayBuffer(length));
    for (const [offset, bytes, n] of values) {
      if (bytes === 2) data.setUint16(offset, n, true);
      else data.setUint32(offset, n, true);
    }
    return data.buffer;
  }

  window.downloadTaskInput = async (rows, samples, source, progress = () => {}) => {
    // Construct the file list explicitly so answers can never enter the archive.
    const files = [];
    for (const row of rows) {
      const prefix = rows.length === 1 ? "" : row.id + "/";
      files.push([prefix + "prompt.txt", encoder.encode(samples[row.id].prompt), row.packet.prompt_sha256]);
      for (const [i, image] of row.packet.images.entries()) {
        const name = prefix + String(i + 1).padStart(2, "0") + ".png";
        files.push([name, source(row.id, i), image.sha256]);
      }
    }
    let finished = 0;
    const queue = files.filter(item => typeof item[1] === "string");
    const total = queue.length;
    async function readImages() {
      while (queue.length) {
        const item = queue.shift();
        const result = await fetch(item[1]);
        if (!result.ok) throw new Error("Missing image");
        item[1] = new Uint8Array(await result.arrayBuffer());
        progress(++finished, total);
      }
    }
    await Promise.all(Array.from({length:Math.min(5,total)}, readImages));
    const parts = [], directory = [];
    let offset = 0, size = 0;
    for (const [file, bytes, expected] of files) {
      if (globalThis.crypto?.subtle) {
        const digest = new Uint8Array(await crypto.subtle.digest("SHA-256", bytes));
        const sha = Array.from(digest, v => v.toString(16).padStart(2, "0")).join("");
        if (sha !== expected) throw new Error("The example changed while downloading");
      }
      const name = encoder.encode(file);
      let checksum = -1;
      for (const byte of bytes) checksum = crc[(checksum ^ byte) & 255] ^ (checksum >>> 8);
      const common = [[4,2,20],[12,2,33],[14,4,~checksum],[18,4,bytes.length],
        [22,4,bytes.length],[26,2,name.length]];
      parts.push(header(30, [[0,4,0x04034b50], ...common]), name, bytes);
      // Match pack_input.py's fixed ZipInfo date, creator system and permissions.
      directory.push(header(46, [[0,4,0x02014b50],[4,2,(3 << 8) | 20],
        ...common.map(([i, n, value]) => [i+2,n,value]),[38,4,0o600 << 16],[42,4,offset]]), name);
      offset += 30 + name.length + bytes.length;
      size += 46 + name.length;
    }
    const end = header(22, [[0,4,0x06054b50],[8,2,files.length],[10,2,files.length],
      [12,4,size],[16,4,offset]]);
    const zip = new Blob([...parts, ...directory, end], {type:"application/zip"});
    const link = document.createElement("a");
    link.href = URL.createObjectURL(zip);
    link.download = rows.length === 1 ? "LLM2Bio-" + rows[0].id.toUpperCase() + "-input.zip"
      : "LLM2Bio-" + rows.length + "-Input-Examples.zip";
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 60000);
  };
})();
