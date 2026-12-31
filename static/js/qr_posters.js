/* Handcrafted Illustrated QR Poster Card Renderer (100% Scannable + High-DPI Export) */
(function (global) {
    const SCRIPT_FONT = '"Great Vibes", "Brush Script MT", cursive';
    const SERIF_FONT = '"Playfair Display", Georgia, serif';
    const SANS_FONT = '"Outfit", "Inter", Arial, sans-serif';

    function roundRect(ctx, x, y, w, h, r) {
        ctx.beginPath();
        ctx.moveTo(x + r, y);
        ctx.arcTo(x + w, y, x + w, y + h, r);
        ctx.arcTo(x + w, y + h, x, y + h, r);
        ctx.arcTo(x, y + h, x, y, r);
        ctx.arcTo(x, y, x + w, y, r);
        ctx.closePath();
    }

    function drawHeart(ctx, cx, cy, size, fill) {
        ctx.save();
        ctx.translate(cx, cy);
        ctx.beginPath();
        ctx.moveTo(0, size * 0.34);
        ctx.bezierCurveTo(-size * 0.62, -size * 0.08, -size * 0.60, -size * 0.62, 0, -size * 0.24);
        ctx.bezierCurveTo(size * 0.60, -size * 0.62, size * 0.62, -size * 0.08, 0, size * 0.34);
        ctx.closePath();
        ctx.fillStyle = fill;
        ctx.fill();
        ctx.restore();
    }

    function drawStar(ctx, cx, cy, spikes, outerR, innerR, fill) {
        ctx.save();
        ctx.beginPath();
        for (let i = 0; i < spikes * 2; i++) {
            const r = i % 2 === 0 ? outerR : innerR;
            const a = (i * Math.PI) / spikes - Math.PI / 2;
            const x = cx + Math.cos(a) * r;
            const y = cy + Math.sin(a) * r;
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        }
        ctx.closePath();
        ctx.fillStyle = fill;
        ctx.fill();
        ctx.restore();
    }

    function drawSparkle(ctx, cx, cy, r, fill) {
        ctx.save();
        ctx.beginPath();
        ctx.moveTo(cx, cy - r);
        ctx.quadraticCurveTo(cx + r * 0.16, cy - r * 0.16, cx + r, cy);
        ctx.quadraticCurveTo(cx + r * 0.16, cy + r * 0.16, cx, cy + r);
        ctx.quadraticCurveTo(cx - r * 0.16, cy + r * 0.16, cx - r, cy);
        ctx.quadraticCurveTo(cx - r * 0.16, cy - r * 0.16, cx, cy - r);
        ctx.closePath();
        ctx.fillStyle = fill;
        ctx.fill();
        ctx.restore();
    }

    // Seeded pseudo-random for consistent gorgeous decorative dots/splashes
    function rng(seed) {
        let s = seed >>> 0;
        return () => {
            s = (s * 1664525 + 1013904223) >>> 0;
            return s / 4294967296;
        };
    }

    // Fit font size nicely so user-edited long text never clips outside card
    function fitText(ctx, text, maxW, startSize, minSize, fontSpecFn) {
        let sz = startSize;
        while (sz > minSize) {
            ctx.font = fontSpecFn(sz);
            if (ctx.measureText(text).width <= maxW) break;
            sz -= 2;
        }
        return sz;
    }

    function drawMultilineText(ctx, text, cx, y, lineH) {
        const lines = String(text || '').split(/\n|•/).map(l => l.trim()).filter(Boolean);
        if (lines.length === 0) return;
        lines.forEach((line, i) => ctx.fillText(line, cx, y + i * lineH));
    }

    // Draw Heart-Framed Rotated QR (100% SCANNABLE: whole intact QR rotated 45° inside heart lobes!)
    function drawHeartQrComposite(ctx, qrImg, cx, cy, qrSide, colorHex, seed) {
        // 1. Subtle decorative mini QR-like pattern ONLY in the two rounded top heart lobes (outside the intact QR square!)
        const rand = rng(seed || 77);
        const lobeR = qrSide * 0.44;
        const lobeOffset = qrSide * 0.305;
        const lobes = [
            { x: cx - lobeOffset, y: cy - qrSide * 0.25 },
            { x: cx + lobeOffset, y: cy - qrSide * 0.25 },
        ];
        const cell = Math.max(4, Math.round(qrSide / 26));
        const halfDiag = (qrSide * Math.SQRT2) / 2;

        // Clip strictly to crisp heart shape while keeping center square 100% clean
        ctx.save();
        ctx.beginPath();
        for (const l of lobes) {
            ctx.moveTo(l.x + lobeR, l.y);
            ctx.arc(l.x, l.y, lobeR, 0, Math.PI * 2);
        }
        ctx.clip();

        // Fill decorative rounded dots ONLY outside the rotated QR bounding box (keeps QR quiet zone pure!)
        const padClear = qrSide * 0.52;
        const minX = cx - qrSide * 0.85, maxX = cx + qrSide * 0.85;
        const minY = cy - qrSide * 0.82, maxY = cy + qrSide * 0.12;
        ctx.fillStyle = colorHex;
        for (let gy = minY; gy < maxY; gy += cell) {
            for (let gx = minX; gx < maxX; gx += cell) {
                // Transform into rotated QR coordinates
                const dx = gx - cx, dy = gy - cy;
                const rx = (dx + dy) * Math.SQRT1_2;
                const ry = (-dx + dy) * Math.SQRT1_2;
                if (Math.abs(rx) < padClear && Math.abs(ry) < padClear) continue;
                // Keep clean margin inside rounded heart lobe edge
                const inLobe = lobes.some(l => Math.hypot(gx - l.x, gy - l.y) < lobeR - cell * 0.55);
                if (!inLobe) continue;
                if (rand() > 0.38) {
                    ctx.beginPath();
                    if (rand() > 0.45) {
                        ctx.arc(gx, gy, cell * 0.38, 0, Math.PI * 2);
                    } else {
                        roundRect(ctx, gx - cell * 0.38, gy - cell * 0.38, cell * 0.76, cell * 0.76, cell * 0.18);
                    }
                    ctx.fill();
                }
            }
        }
        ctx.restore();

        // 2. Draw the REAL, 100% INTACT QR code rotated 45 degrees right inside the heart diamond!
        ctx.save();
        ctx.translate(cx, cy + qrSide * 0.04);
        ctx.rotate(Math.PI / 4);
        // Clean tiny white backdrop so decorative dots never touch finder eyes
        const qrPad = qrSide * 0.025;
        roundRect(ctx, -qrSide / 2 - qrPad, -qrSide / 2 - qrPad, qrSide + qrPad * 2, qrSide + qrPad * 2, qrSide * 0.03);
        ctx.fillStyle = '#fffdf8';
        ctx.fill();
        ctx.drawImage(qrImg, -qrSide / 2, -qrSide / 2, qrSide, qrSide);
        ctx.restore();
    }

    function drawArchPath(ctx, x, y, w, h, topRadius) {
        ctx.beginPath();
        ctx.moveTo(x, y + h);
        ctx.lineTo(x, y + topRadius);
        ctx.quadraticCurveTo(x, y, x + w / 2, y);
        ctx.quadraticCurveTo(x + w, y, x + w, y + topRadius);
        ctx.lineTo(x + w, y + h);
        ctx.closePath();
    }

    function drawLantern(ctx, cx, topY, scale, bodyColor, glowColor) {
        ctx.save();
        // Hanging chain
        ctx.strokeStyle = '#d4a34a';
        ctx.lineWidth = 2.5 * scale;
        ctx.beginPath();
        ctx.moveTo(cx, 0);
        ctx.lineTo(cx, topY);
        ctx.stroke();
        // Soft outer glow
        const g = ctx.createRadialGradient(cx, topY + 52 * scale, 4 * scale, cx, topY + 52 * scale, 60 * scale);
        g.addColorStop(0, glowColor);
        g.addColorStop(1, 'rgba(253, 224, 71, 0)');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(cx, topY + 52 * scale, 60 * scale, 0, Math.PI * 2);
        ctx.fill();
        // Cap
        ctx.fillStyle = '#d4a34a';
        roundRect(ctx, cx - 10 * scale, topY, 20 * scale, 10 * scale, 4 * scale);
        ctx.fill();
        // Lantern body
        ctx.beginPath();
        ctx.moveTo(cx - 12 * scale, topY + 10 * scale);
        ctx.lineTo(cx + 12 * scale, topY + 10 * scale);
        ctx.lineTo(cx + 22 * scale, topY + 46 * scale);
        ctx.lineTo(cx + 12 * scale, topY + 80 * scale);
        ctx.lineTo(cx - 12 * scale, topY + 80 * scale);
        ctx.lineTo(cx - 22 * scale, topY + 46 * scale);
        ctx.closePath();
        ctx.fillStyle = bodyColor;
        ctx.fill();
        ctx.lineWidth = 2.5 * scale;
        ctx.strokeStyle = '#fcd34d';
        ctx.stroke();
        // Inner warm window
        ctx.fillStyle = '#fef08a';
        ctx.beginPath();
        ctx.ellipse(cx, topY + 46 * scale, 8 * scale, 18 * scale, 0, 0, Math.PI * 2);
        ctx.fill();
        // Bottom finial
        ctx.fillStyle = '#d4a34a';
        ctx.beginPath();
        ctx.moveTo(cx - 6 * scale, topY + 80 * scale);
        ctx.lineTo(cx + 6 * scale, topY + 80 * scale);
        ctx.lineTo(cx, topY + 96 * scale);
        ctx.closePath();
        ctx.fill();
        ctx.restore();
    }

    function drawDiya(ctx, cx, cy, scale) {
        ctx.save();
        // Radiant halo
        const glow = ctx.createRadialGradient(cx, cy - 30 * scale, 6 * scale, cx, cy - 25 * scale, 95 * scale);
        glow.addColorStop(0, 'rgba(253, 224, 71, 0.72)');
        glow.addColorStop(0.5, 'rgba(249, 115, 22, 0.25)');
        glow.addColorStop(1, 'rgba(249, 115, 22, 0)');
        ctx.fillStyle = glow;
        ctx.beginPath();
        ctx.arc(cx, cy - 25 * scale, 95 * scale, 0, Math.PI * 2);
        ctx.fill();
        // Flame
        ctx.beginPath();
        ctx.moveTo(cx, cy - 68 * scale);
        ctx.bezierCurveTo(cx + 24 * scale, cy - 34 * scale, cx + 22 * scale, cy - 8 * scale, cx, cy - 6 * scale);
        ctx.bezierCurveTo(cx - 22 * scale, cy - 8 * scale, cx - 24 * scale, cy - 34 * scale, cx, cy - 68 * scale);
        ctx.fillStyle = '#f97316';
        ctx.fill();
        ctx.beginPath();
        ctx.moveTo(cx, cy - 48 * scale);
        ctx.bezierCurveTo(cx + 12 * scale, cy - 26 * scale, cx + 10 * scale, cy - 10 * scale, cx, cy - 8 * scale);
        ctx.bezierCurveTo(cx - 10 * scale, cy - 10 * scale, cx - 12 * scale, cy - 26 * scale, cx, cy - 48 * scale);
        ctx.fillStyle = '#fef08a';
        ctx.fill();
        // Clay bowl
        ctx.beginPath();
        ctx.moveTo(cx - 52 * scale, cy);
        ctx.quadraticCurveTo(cx, cy + 44 * scale, cx + 52 * scale, cy);
        ctx.closePath();
        const bowlG = ctx.createLinearGradient(cx, cy, cx, cy + 40 * scale);
        bowlG.addColorStop(0, '#d97706');
        bowlG.addColorStop(1, '#7c2d12');
        ctx.fillStyle = bowlG;
        ctx.fill();
        // Decorative rim
        ctx.fillStyle = '#fbbf24';
        ctx.beginPath();
        ctx.ellipse(cx, cy, 52 * scale, 9 * scale, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = '#92400e';
        ctx.beginPath();
        ctx.ellipse(cx, cy, 42 * scale, 5 * scale, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
    }

    function drawBalloon(ctx, cx, cy, r, color, stringLen) {
        ctx.save();
        ctx.strokeStyle = 'rgba(100,116,139,0.4)';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(cx, cy + r * 1.15);
        ctx.quadraticCurveTo(cx + r * 0.25, cy + r * 1.15 + stringLen * 0.5, cx - r * 0.1, cy + r * 1.15 + stringLen);
        ctx.stroke();

        ctx.fillStyle = color;
        ctx.beginPath();
        ctx.ellipse(cx, cy, r * 0.88, r * 1.08, 0, 0, Math.PI * 2);
        ctx.fill();
        // Gloss highlight
        ctx.fillStyle = 'rgba(255,255,255,0.42)';
        ctx.beginPath();
        ctx.ellipse(cx - r * 0.28, cy - r * 0.34, r * 0.18, r * 0.30, -0.45, 0, Math.PI * 2);
        ctx.fill();
        // Knot
        ctx.fillStyle = color;
        ctx.beginPath();
        ctx.moveTo(cx - 5, cy + r * 1.07);
        ctx.lineTo(cx + 5, cy + r * 1.07);
        ctx.lineTo(cx, cy + r * 1.18);
        ctx.closePath();
        ctx.fill();
        ctx.restore();
    }

    // ============ INDIVIDUAL POSTER RENDERERS (720×960 reference space) ============

    function renderLoveEnvelope(ctx, W, H, qrImg, opts) {
        // Warm cream outer backdrop (matches reference photo!)
        ctx.fillStyle = '#e7ddd0';
        ctx.fillRect(0, 0, W, H);

        // Soft ambient drop shadow behind the envelope + card
        ctx.save();
        ctx.fillStyle = 'rgba(60, 48, 38, 0.08)';
        roundRect(ctx, 64, 540, W - 128, 380, 12);
        ctx.fill();
        ctx.restore();

        // Envelope back open inside V
        ctx.fillStyle = '#536c5e';
        ctx.beginPath();
        ctx.moveTo(64, 560);
        ctx.lineTo(W / 2, 420);
        ctx.lineTo(W - 64, 560);
        ctx.lineTo(W - 64, 912);
        ctx.lineTo(64, 912);
        ctx.closePath();
        ctx.fill();

        // Crisp ivory invitation card rising out of the envelope
        const cardX = 104, cardY = 58, cardW = W - 208, cardH = 740;
        ctx.save();
        ctx.shadowColor = 'rgba(50, 40, 30, 0.12)';
        ctx.shadowBlur = 24;
        ctx.shadowOffsetY = 8;
        ctx.fillStyle = '#fffdf8';
        ctx.fillRect(cardX, cardY, cardW, cardH);
        ctx.restore();

        // Delicate gold inner border
        ctx.strokeStyle = '#dfd1b8';
        ctx.lineWidth = 2.5;
        ctx.strokeRect(cardX + 18, cardY + 18, cardW - 36, cardH - 36);

        // Top flowing calligraphy headline ("For You My Cutie")
        const heading = opts.heading || 'For You My Cutie';
        ctx.fillStyle = '#3f4742';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        const hs = fitText(ctx, heading, cardW - 66, 78, 42, s => `${s}px ${SCRIPT_FONT}`);
        ctx.font = `${hs}px ${SCRIPT_FONT}`;
        ctx.fillText(heading, W / 2, 160);

        // Delicate gold serif subtitle
        const sub = opts.subtitle || 'With all my heart';
        if (sub) {
            ctx.fillStyle = '#9f865b';
            const ss = fitText(ctx, sub, cardW - 80, 26, 16, s => `600 ${s}px ${SERIF_FONT}`);
            ctx.font = `600 ${ss}px ${SERIF_FONT}`;
            ctx.fillText(sub, W / 2, 232);
        }

        // HEART-SHAPED ROTATED QR CODE (100% intact & scannable!)
        drawHeartQrComposite(ctx, qrImg, W / 2, 412, 212, '#7d1725', 99);

        // Sage-green folded front envelope flaps (drawn OVER bottom of card!)
        // Left side flap
        ctx.fillStyle = '#738d7f';
        ctx.beginPath();
        ctx.moveTo(64, 560);
        ctx.lineTo(W / 2, 742);
        ctx.lineTo(64, 912);
        ctx.closePath();
        ctx.fill();

        // Right side flap
        ctx.fillStyle = '#799385';
        ctx.beginPath();
        ctx.moveTo(W - 64, 560);
        ctx.lineTo(W / 2, 742);
        ctx.lineTo(W - 64, 912);
        ctx.closePath();
        ctx.fill();

        // Bottom triangular flap
        ctx.fillStyle = '#859d8f';
        ctx.beginPath();
        ctx.moveTo(64, 912);
        ctx.lineTo(W / 2, 706);
        ctx.lineTo(W - 64, 912);
        ctx.closePath();
        ctx.fill();

        // Subtle crisp flap crease highlight
        ctx.strokeStyle = 'rgba(255,255,255,0.22)';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(64, 912);
        ctx.lineTo(W / 2, 706);
        ctx.lineTo(W - 64, 912);
        ctx.stroke();

        // Burgundy Wax Seal with embossed pink heart!
        const sealY = 706;
        ctx.save();
        ctx.shadowColor = 'rgba(55, 20, 24, 0.28)';
        ctx.shadowBlur = 14;
        ctx.shadowOffsetY = 5;
        ctx.fillStyle = '#8c2330';
        ctx.beginPath();
        // Organic slightly wavy wax circle
        for (let a = 0; a <= Math.PI * 2 + 0.1; a += 0.25) {
            const rr = 48 + Math.sin(a * 5) * 2.8 + Math.cos(a * 3) * 2.0;
            const px = W / 2 + Math.cos(a) * rr;
            const py = sealY + Math.sin(a) * rr;
            if (a === 0) ctx.moveTo(px, py);
            else ctx.lineTo(px, py);
        }
        ctx.closePath();
        ctx.fill();
        ctx.restore();

        // Wax inner rim + heart
        ctx.strokeStyle = 'rgba(255, 200, 205, 0.26)';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(W / 2, sealY, 37, 0, Math.PI * 2);
        ctx.stroke();
        drawHeart(ctx, W / 2, sealY + 4, 34, '#d96b78');

        // Bottom white serif message on envelope
        const footer = opts.footer || 'Scan to open\na little surprise';
        ctx.fillStyle = '#fffdf8';
        ctx.textAlign = 'center';
        ctx.font = `600 28px ${SERIF_FONT}`;
        const flines = footer.split(/\n/).filter(Boolean);
        if (flines.length === 1 && footer.length > 22) {
            const words = footer.split(' ');
            const mid = Math.ceil(words.length / 2);
            drawMultilineText(ctx, `${words.slice(0, mid).join(' ')}\n${words.slice(mid).join(' ')}`, W / 2, 816, 36);
        } else {
            drawMultilineText(ctx, footer, W / 2, flines.length > 1 ? 814 : 834, 36);
        }
    }

    function renderPastelPolaroid(ctx, W, H, qrImg, opts) {
        const bg = ctx.createLinearGradient(0, 0, W, H);
        bg.addColorStop(0, '#fce7f3');
        bg.addColorStop(0.5, '#f3e8ff');
        bg.addColorStop(1, '#ffedd5');
        ctx.fillStyle = bg;
        ctx.fillRect(0, 0, W, H);

        // Floating sparkles & cute hearts
        const rand = rng(42);
        for (let i = 0; i < 16; i++) {
            drawSparkle(ctx, 40 + rand() * (W - 80), 40 + rand() * (H - 80), 8 + rand() * 14, i % 2 ? 'rgba(168,85,247,0.28)' : 'rgba(251,113,133,0.32)');
        }
        drawHeart(ctx, 108, 128, 36, '#fb7185');
        drawHeart(ctx, W - 110, 150, 28, '#c084fc');
        drawHeart(ctx, 118, H - 120, 26, '#f472b6');
        drawHeart(ctx, W - 102, H - 140, 34, '#fb923c');

        // Tilted cute polaroid card
        ctx.save();
        ctx.translate(W / 2, H / 2 + 6);
        ctx.rotate(-0.025);
        ctx.shadowColor = 'rgba(147, 51, 234, 0.16)';
        ctx.shadowBlur = 32;
        ctx.shadowOffsetY = 16;
        roundRect(ctx, -268, -372, 536, 744, 28);
        ctx.fillStyle = '#ffffff';
        ctx.fill();
        ctx.restore();

        // Washi tape strips on top corners
        ctx.save();
        ctx.translate(185, 112); ctx.rotate(-0.35);
        ctx.fillStyle = 'rgba(251, 113, 133, 0.55)';
        ctx.fillRect(-56, -15, 112, 30);
        ctx.restore();
        ctx.save();
        ctx.translate(W - 195, 96); ctx.rotate(0.28);
        ctx.fillStyle = 'rgba(192, 132, 252, 0.55)';
        ctx.fillRect(-56, -15, 112, 30);
        ctx.restore();

        // Heading + subtitle
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        const heading = opts.heading || 'Just For You';
        const hs = fitText(ctx, heading, 440, 74, 42, s => `${s}px ${SCRIPT_FONT}`);
        ctx.font = `${hs}px ${SCRIPT_FONT}`;
        ctx.fillStyle = '#9333ea';
        ctx.fillText(heading, W / 2, 206);

        const sub = opts.subtitle || 'Sweetest vibes only';
        ctx.font = `600 22px ${SERIF_FONT}`;
        ctx.fillStyle = '#ec4899';
        ctx.fillText(sub, W / 2, 266);

        // Soft framed QR
        roundRect(ctx, 166, 308, 388, 388, 28);
        ctx.fillStyle = '#fdf4ff';
        ctx.fill();
        ctx.lineWidth = 3;
        ctx.strokeStyle = '#e9d5ff';
        ctx.stroke();
        ctx.drawImage(qrImg, 184, 326, 352, 352);

        // Cute footer pill
        const footer = opts.footer || 'Scan & smile!';
        ctx.font = `700 26px ${SANS_FONT}`;
        const fw = Math.min(430, ctx.measureText(footer).width + 64);
        roundRect(ctx, (W - fw) / 2, 740, fw, 58, 29);
        const fg = ctx.createLinearGradient((W - fw) / 2, 740, (W + fw) / 2, 798);
        fg.addColorStop(0, '#a855f7');
        fg.addColorStop(1, '#fb7185');
        ctx.fillStyle = fg;
        ctx.fill();
        ctx.fillStyle = '#ffffff';
        ctx.fillText(footer, W / 2, 769);
    }

    function renderRoyalWedding(ctx, W, H, qrImg, opts) {
        const bg = ctx.createLinearGradient(0, 0, W, H);
        bg.addColorStop(0, '#4a0e1b');
        bg.addColorStop(0.5, '#6b1627');
        bg.addColorStop(1, '#3b0a14');
        ctx.fillStyle = bg;
        ctx.fillRect(0, 0, W, H);

        // Corner gold sparkles
        for (const [sx, sy] of [[52, 52], [W - 52, 52], [52, H - 52], [W - 52, H - 52]]) {
            drawSparkle(ctx, sx, sy, 20, 'rgba(252, 211, 77, 0.5)');
        }
        ctx.strokeStyle = 'rgba(217, 169, 82, 0.5)';
        ctx.lineWidth = 3;
        ctx.strokeRect(28, 28, W - 56, H - 56);

        // Ornate ivory arch card
        ctx.save();
        ctx.shadowColor = 'rgba(0, 0, 0, 0.35)';
        ctx.shadowBlur = 30;
        drawArchPath(ctx, 88, 72, W - 176, H - 156, 220);
        ctx.fillStyle = '#fffdf7';
        ctx.fill();
        ctx.restore();

        drawArchPath(ctx, 106, 90, W - 212, H - 192, 202);
        ctx.strokeStyle = '#d4a34a';
        ctx.lineWidth = 3;
        ctx.stroke();

        // Top gold diamond flourish
        drawStar(ctx, W / 2, 146, 8, 20, 9, '#d4a34a');

        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        const heading = opts.heading || 'Save The Date';
        const hs = fitText(ctx, heading, 440, 74, 42, s => `${s}px ${SCRIPT_FONT}`);
        ctx.font = `${hs}px ${SCRIPT_FONT}`;
        ctx.fillStyle = '#6b1627';
        ctx.fillText(heading, W / 2, 238);

        const sub = opts.subtitle || "You're warmly invited";
        ctx.font = `600 22px ${SERIF_FONT}`;
        ctx.fillStyle = '#b45309';
        ctx.fillText(sub, W / 2, 298);

        // Hairline divider
        ctx.strokeStyle = '#e5c98b';
        ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(210, 330); ctx.lineTo(W - 210, 330); ctx.stroke();

        // Framed QR
        roundRect(ctx, 178, 360, 364, 364, 20);
        ctx.fillStyle = '#fffbf0';
        ctx.fill();
        ctx.strokeStyle = '#d4a34a';
        ctx.lineWidth = 3;
        ctx.stroke();
        ctx.drawImage(qrImg, 194, 376, 332, 332);

        const footer = opts.footer || 'Scan for wedding details';
        ctx.font = `600 24px ${SERIF_FONT}`;
        ctx.fillStyle = '#7f1d1d';
        ctx.fillText(footer, W / 2, 796);
    }

    function renderDiwaliGlow(ctx, W, H, qrImg, opts) {
        const bg = ctx.createLinearGradient(0, 0, 0, H);
        bg.addColorStop(0, '#1e1136');
        bg.addColorStop(0.55, '#3b1540');
        bg.addColorStop(1, '#7c2d12');
        ctx.fillStyle = bg;
        ctx.fillRect(0, 0, W, H);

        // Warm festive bokeh circles
        const rand = rng(108);
        for (let i = 0; i < 24; i++) {
            ctx.fillStyle = i % 2 ? 'rgba(251, 191, 36, 0.14)' : 'rgba(249, 115, 22, 0.14)';
            ctx.beginPath();
            ctx.arc(rand() * W, rand() * H, 16 + rand() * 44, 0, Math.PI * 2);
            ctx.fill();
        }

        // Top marigold toran garland
        for (let x = 0; x <= W; x += 48) {
            const sag = Math.sin((x / W) * Math.PI) * 34;
            ctx.fillStyle = (Math.round(x / 48) % 2 === 0) ? '#f59e0b' : '#ea580c';
            ctx.beginPath();
            ctx.arc(x, 26 + sag, 20, 0, Math.PI * 2);
            ctx.fill();
        }
        for (let x = 72; x < W - 60; x += 96) {
            drawSparkle(ctx, x, 92 + Math.sin((x / W) * Math.PI) * 26, 12, '#fde047');
        }

        // Cream ornate festive arch card
        ctx.save();
        ctx.shadowColor = 'rgba(251, 191, 36, 0.35)';
        ctx.shadowBlur = 32;
        drawArchPath(ctx, 96, 108, W - 192, 650, 150);
        ctx.fillStyle = '#fffbeb';
        ctx.fill();
        ctx.restore();
        drawArchPath(ctx, 112, 124, W - 224, 618, 136);
        ctx.strokeStyle = '#d97706';
        ctx.lineWidth = 3;
        ctx.stroke();

        // Heading
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        const heading = opts.heading || 'Shubh Diwali';
        const hs = fitText(ctx, heading, 440, 74, 42, s => `${s}px ${SCRIPT_FONT}`);
        ctx.font = `${hs}px ${SCRIPT_FONT}`;
        ctx.fillStyle = '#b45309';
        ctx.fillText(heading, W / 2, 222);

        const sub = opts.subtitle || 'May light fill your life';
        ctx.font = `600 22px ${SERIF_FONT}`;
        ctx.fillStyle = '#ea580c';
        ctx.fillText(sub, W / 2, 282);

        // QR Frame
        roundRect(ctx, 184, 316, 352, 352, 22);
        ctx.fillStyle = '#ffffff';
        ctx.fill();
        ctx.strokeStyle = '#f59e0b';
        ctx.lineWidth = 4;
        ctx.stroke();
        ctx.drawImage(qrImg, 200, 332, 320, 320);

        const footer = opts.footer || 'Scan for festive wishes';
        ctx.font = `700 23px ${SANS_FONT}`;
        ctx.fillStyle = '#fef3c7';
        ctx.fillText(footer, W / 2, 818);

        // Glowing Diyas flanking bottom!
        drawDiya(ctx, 138, 868, 1.0);
        drawDiya(ctx, W - 138, 868, 1.0);
        drawSparkle(ctx, W / 2, 886, 14, '#fde047');
    }

    function renderHoliSplash(ctx, W, H, qrImg, opts) {
        ctx.fillStyle = '#fffdf9';
        ctx.fillRect(0, 0, W, H);

        // Vibrant layered gulal color explosions around corners/edges!
        const splashes = [
            { x: 70, y: 80, r: 170, c: 'rgba(236, 72, 153, 0.72)' },
            { x: W - 60, y: 120, r: 165, c: 'rgba(6, 182, 212, 0.72)' },
            { x: 80, y: H - 90, r: 185, c: 'rgba(250, 204, 21, 0.78)' },
            { x: W - 75, y: H - 105, r: 190, c: 'rgba(139, 92, 246, 0.72)' },
            { x: W / 2 - 190, y: 190, r: 90, c: 'rgba(34, 197, 94, 0.55)' },
            { x: W / 2 + 190, y: H - 190, r: 100, c: 'rgba(249, 115, 22, 0.62)' },
        ];
        const rand = rng(2026);
        for (const sp of splashes) {
            ctx.fillStyle = sp.c;
            ctx.beginPath();
            ctx.arc(sp.x, sp.y, sp.r, 0, Math.PI * 2);
            ctx.fill();
            // Powder splatter droplets radiating out
            for (let k = 0; k < 14; k++) {
                const ang = rand() * Math.PI * 2;
                const dist = sp.r + 12 + rand() * 88;
                ctx.beginPath();
                ctx.arc(sp.x + Math.cos(ang) * dist, sp.y + Math.sin(ang) * dist, 5 + rand() * 16, 0, Math.PI * 2);
                ctx.fill();
            }
        }

        // Crisp white center poster card
        ctx.save();
        ctx.shadowColor = 'rgba(15, 23, 42, 0.16)';
        ctx.shadowBlur = 32;
        ctx.shadowOffsetY = 12;
        roundRect(ctx, 96, 110, W - 192, H - 220, 36);
        ctx.fillStyle = '#ffffff';
        ctx.fill();
        ctx.restore();

        // Rainbow accent bar at top of card
        const rb = ctx.createLinearGradient(96, 110, W - 96, 110);
        rb.addColorStop(0, '#ec4899');
        rb.addColorStop(0.35, '#facc15');
        rb.addColorStop(0.68, '#06b6d4');
        rb.addColorStop(1, '#8b5cf6');
        roundRect(ctx, 130, 140, W - 260, 12, 6);
        ctx.fillStyle = rb;
        ctx.fill();

        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        const heading = opts.heading || 'Happy Holi';
        const hs = fitText(ctx, heading, 440, 80, 44, s => `800 ${s}px ${SANS_FONT}`);
        ctx.font = `800 ${hs}px ${SANS_FONT}`;
        const hg = ctx.createLinearGradient(180, 210, W - 180, 250);
        hg.addColorStop(0, '#db2777');
        hg.addColorStop(0.5, '#7c3aed');
        hg.addColorStop(1, '#0891b2');
        ctx.fillStyle = hg;
        ctx.fillText(heading, W / 2, 224);

        const sub = opts.subtitle || 'Colors of joy & happiness';
        ctx.font = `600 22px ${SERIF_FONT}`;
        ctx.fillStyle = '#475569';
        ctx.fillText(sub, W / 2, 286);

        // QR
        roundRect(ctx, 174, 326, 372, 372, 26);
        ctx.fillStyle = '#ffffff';
        ctx.fill();
        ctx.lineWidth = 4;
        ctx.strokeStyle = '#f472b6';
        ctx.stroke();
        ctx.drawImage(qrImg, 190, 342, 340, 340);

        const footer = opts.footer || 'Scan for a colorful surprise';
        ctx.font = `700 22px ${SANS_FONT}`;
        const fw = Math.min(440, ctx.measureText(footer).width + 58);
        roundRect(ctx, (W - fw) / 2, 740, fw, 56, 28);
        ctx.fillStyle = '#db2777';
        ctx.fill();
        ctx.fillStyle = '#ffffff';
        ctx.fillText(footer, W / 2, 768);
    }

    function renderEidMubarak(ctx, W, H, qrImg, opts) {
        const bg = ctx.createLinearGradient(0, 0, 0, H);
        bg.addColorStop(0, '#022c22');
        bg.addColorStop(0.55, '#064e3b');
        bg.addColorStop(1, '#065f46');
        ctx.fillStyle = bg;
        ctx.fillRect(0, 0, W, H);

        // Subtle gold stars
        const rand = rng(786);
        for (let i = 0; i < 24; i++) {
            drawStar(ctx, 40 + rand() * (W - 80), 30 + rand() * 320, 4, 5 + rand() * 8, 2 + rand() * 3, 'rgba(253, 230, 138, 0.7)');
        }
        // Crescent Moon
        ctx.save();
        ctx.fillStyle = '#fde68a';
        ctx.beginPath(); ctx.arc(W / 2, 92, 46, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#033528';
        ctx.beginPath(); ctx.arc(W / 2 + 18, 82, 40, 0, Math.PI * 2); ctx.fill();
        ctx.restore();
        drawStar(ctx, W / 2 + 34, 72, 5, 11, 5, '#fde68a');

        // Hanging gold fanoos lanterns
        drawLantern(ctx, 94, 118, 0.92, '#047857', 'rgba(253,224,71,0.5)');
        drawLantern(ctx, W - 94, 102, 1.0, '#0f766e', 'rgba(253,224,71,0.5)');

        // Ivory pointed arch card
        ctx.save();
        ctx.shadowColor = 'rgba(0,0,0,0.3)';
        ctx.shadowBlur = 30;
        drawArchPath(ctx, 110, 168, W - 220, 650, 210);
        ctx.fillStyle = '#fffdf7';
        ctx.fill();
        ctx.restore();
        drawArchPath(ctx, 126, 184, W - 252, 618, 194);
        ctx.strokeStyle = '#d4a34a';
        ctx.lineWidth = 3;
        ctx.stroke();

        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        const heading = opts.heading || 'Eid Mubarak';
        const hs = fitText(ctx, heading, 400, 74, 42, s => `${s}px ${SCRIPT_FONT}`);
        ctx.font = `${hs}px ${SCRIPT_FONT}`;
        ctx.fillStyle = '#065f46';
        ctx.fillText(heading, W / 2, 290);

        const sub = opts.subtitle || 'Peace, joy & blessings';
        ctx.font = `600 22px ${SERIF_FONT}`;
        ctx.fillStyle = '#b45309';
        ctx.fillText(sub, W / 2, 348);

        roundRect(ctx, 188, 386, 344, 344, 22);
        ctx.fillStyle = '#f0fdf9';
        ctx.fill();
        ctx.strokeStyle = '#10b981';
        ctx.lineWidth = 3;
        ctx.stroke();
        ctx.drawImage(qrImg, 204, 402, 312, 312);

        const footer = opts.footer || 'Scan for greetings';
        ctx.font = `600 24px ${SERIF_FONT}`;
        ctx.fillStyle = '#fde68a';
        ctx.fillText(footer, W / 2, 876);
    }

    function renderBirthdayPop(ctx, W, H, qrImg, opts) {
        const bg = ctx.createLinearGradient(0, 0, W, H);
        bg.addColorStop(0, '#f3e8ff');
        bg.addColorStop(0.55, '#fffbeb');
        bg.addColorStop(1, '#fce7f3');
        ctx.fillStyle = bg;
        ctx.fillRect(0, 0, W, H);

        // Confetti dots & ribbons
        const rand = rng(555);
        const colors = ['#7c3aed', '#ec4899', '#f59e0b', '#06b6d4', '#10b981'];
        for (let i = 0; i < 36; i++) {
            ctx.save();
            ctx.translate(rand() * W, rand() * H);
            ctx.rotate(rand() * Math.PI);
            ctx.fillStyle = colors[i % colors.length];
            ctx.globalAlpha = 0.55;
            if (i % 3 === 0) ctx.fillRect(-8, -3, 16, 6);
            else { ctx.beginPath(); ctx.arc(0, 0, 5 + rand() * 5, 0, Math.PI * 2); ctx.fill(); }
            ctx.restore();
        }

        // Bunting flag garland across top
        ctx.strokeStyle = '#94a3b8';
        ctx.lineWidth = 2.5;
        ctx.beginPath(); ctx.moveTo(0, 42); ctx.quadraticCurveTo(W / 2, 96, W, 42); ctx.stroke();
        for (let i = 0; i < 9; i++) {
            const x = 40 + i * 80;
            const y = 48 + Math.sin((x / W) * Math.PI) * 28;
            ctx.fillStyle = colors[i % colors.length];
            ctx.beginPath();
            ctx.moveTo(x - 22, y);
            ctx.lineTo(x + 22, y);
            ctx.lineTo(x, y + 48);
            ctx.closePath();
            ctx.fill();
        }

        // Balloons
        drawBalloon(ctx, 88, 220, 46, '#ec4899', 130);
        drawBalloon(ctx, W - 88, 200, 48, '#7c3aed', 145);
        drawBalloon(ctx, 102, H - 150, 38, '#f59e0b', 90);
        drawBalloon(ctx, W - 102, H - 140, 40, '#06b6d4', 95);

        // Card
        ctx.save();
        ctx.shadowColor = 'rgba(124, 58, 237, 0.16)';
        ctx.shadowBlur = 28;
        ctx.shadowOffsetY = 12;
        roundRect(ctx, 114, 134, W - 228, H - 258, 34);
        ctx.fillStyle = '#ffffff';
        ctx.fill();
        ctx.restore();
        roundRect(ctx, 114, 134, W - 228, H - 258, 34);
        ctx.strokeStyle = '#c4b5fd';
        ctx.lineWidth = 4;
        ctx.stroke();

        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        const heading = opts.heading || 'Happy Birthday';
        const hs = fitText(ctx, heading, 430, 74, 42, s => `${s}px ${SCRIPT_FONT}`);
        ctx.font = `${hs}px ${SCRIPT_FONT}`;
        ctx.fillStyle = '#7c3aed';
        ctx.fillText(heading, W / 2, 238);

        const sub = opts.subtitle || 'Make a wish today!';
        ctx.font = `600 22px ${SERIF_FONT}`;
        ctx.fillStyle = '#d97706';
        ctx.fillText(sub, W / 2, 298);

        roundRect(ctx, 184, 336, 352, 352, 24);
        ctx.fillStyle = '#faf5ff';
        ctx.fill();
        ctx.strokeStyle = '#ddd6fe';
        ctx.lineWidth = 3;
        ctx.stroke();
        ctx.drawImage(qrImg, 200, 352, 320, 320);

        const footer = opts.footer || 'Scan your birthday gift';
        ctx.font = `700 22px ${SANS_FONT}`;
        const fw = Math.min(430, ctx.measureText(footer).width + 58);
        roundRect(ctx, (W - fw) / 2, 732, fw, 56, 28);
        ctx.fillStyle = '#7c3aed';
        ctx.fill();
        ctx.fillStyle = '#fef3c7';
        ctx.fillText(footer, W / 2, 760);
    }

    function renderCafeStandee(ctx, W, H, qrImg, opts) {
        ctx.fillStyle = '#ede3d4';
        ctx.fillRect(0, 0, W, H);

        // Espresso dark wooden table-tent standee
        ctx.save();
        ctx.shadowColor = 'rgba(44, 24, 16, 0.28)';
        ctx.shadowBlur = 32;
        ctx.shadowOffsetY = 18;
        roundRect(ctx, 76, 56, W - 152, H - 112, 36);
        ctx.fillStyle = '#2c1810';
        ctx.fill();
        ctx.restore();

        // Warm cream inner arched menu sheet
        drawArchPath(ctx, 114, 96, W - 228, 678, 130);
        ctx.fillStyle = '#fffaf0';
        ctx.fill();
        drawArchPath(ctx, 128, 110, W - 256, 650, 116);
        ctx.strokeStyle = '#d4a34a';
        ctx.lineWidth = 2.5;
        ctx.stroke();

        // Minimal coffee cup badge
        ctx.save();
        ctx.fillStyle = '#78350f';
        roundRect(ctx, W / 2 - 28, 164, 52, 42, 10);
        ctx.fill();
        ctx.strokeStyle = '#78350f'; ctx.lineWidth = 5;
        ctx.beginPath(); ctx.arc(W / 2 + 24, 185, 11, -Math.PI / 2, Math.PI / 2); ctx.stroke();
        ctx.strokeStyle = '#d4a34a'; ctx.lineWidth = 3; ctx.lineCap = 'round';
        ctx.beginPath(); ctx.moveTo(W / 2 - 12, 152); ctx.quadraticCurveTo(W / 2 - 6, 140, W / 2 - 12, 132); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(W / 2 + 4, 152); ctx.quadraticCurveTo(W / 2 + 10, 140, W / 2 + 4, 132); ctx.stroke();
        ctx.restore();

        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        const heading = opts.heading || 'Scan For Menu';
        const hs = fitText(ctx, heading, 420, 56, 34, s => `700 ${s}px ${SERIF_FONT}`);
        ctx.font = `700 ${hs}px ${SERIF_FONT}`;
        ctx.fillStyle = '#2c1810';
        ctx.fillText(heading, W / 2, 260);

        const sub = opts.subtitle || 'Freshly brewed daily';
        ctx.font = `italic 500 22px ${SERIF_FONT}`;
        ctx.fillStyle = '#b45309';
        ctx.fillText(sub, W / 2, 312);

        roundRect(ctx, 184, 348, 352, 352, 20);
        ctx.fillStyle = '#ffffff';
        ctx.fill();
        ctx.strokeStyle = '#e7d5bc';
        ctx.lineWidth = 3;
        ctx.stroke();
        ctx.drawImage(qrImg, 200, 364, 320, 320);

        const footer = opts.footer || 'ORDER  •  PAY  •  REVIEW';
        ctx.font = `700 24px ${SANS_FONT}`;
        ctx.fillStyle = '#fde68a';
        ctx.fillText(footer, W / 2, 838);
    }

    const RENDERERS = {
        love_envelope: renderLoveEnvelope,
        pastel_polaroid: renderPastelPolaroid,
        royal_wedding: renderRoyalWedding,
        diwali_glow: renderDiwaliGlow,
        holi_splash: renderHoliSplash,
        eid_mubarak: renderEidMubarak,
        birthday_pop: renderBirthdayPop,
        cafe_standee: renderCafeStandee,
    };

    global.DocBindQRPosters = {
        renderToCanvas(targetCanvas, posterKey, qrImg, opts, outWidth) {
            const fn = RENDERERS[posterKey];
            if (!fn) return false;
            const W = 720, H = 960;
            const scale = (outWidth || W) / W;
            targetCanvas.width = Math.round(W * scale);
            targetCanvas.height = Math.round(H * scale);
            const ctx = targetCanvas.getContext('2d');
            ctx.save();
            ctx.scale(scale, scale);
            fn(ctx, W, H, qrImg, opts || {});
            ctx.restore();
            return true;
        },
        has(posterKey) {
            return Boolean(RENDERERS[posterKey]);
        },
    };
})(window);
