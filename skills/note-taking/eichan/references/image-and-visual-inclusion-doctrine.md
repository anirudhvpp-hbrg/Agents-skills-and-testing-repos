# Image & Visual Inclusion Doctrine: Photographic & Diagrammatic Standards for Diagnostic Notes

In an empirical diagnostic knowledge base, visual assets must serve as **irreplaceable evidentiary proof**, never decorative ornamentation.

A self-sustaining note must be legible in both rich graphical interfaces (Obsidian, browsers) and text-only execution environments (plain-text terminal CLIs, headless agent sessions).

## 0. Visual Inclusion Matrix (one-page verdict)

| Media type | Verdict | Rule and replacement |
|---|---|---|
| Physical defect photo | **REQUIRED** | Compressed WebP/PNG in `assets/`; caption, coordinates, text fallback. |
| Spatial floor plan / layout | **REQUIRED** | Vector SVG or clean WebP showing boundaries and sensor coordinates. |
| Continuous waveform (audio, RF, thermal) | **REQUIRED** | Waterfall / spectrogram / heatmap; numbers alone lose the distribution. |
| Sequence or state flow | **REQUIRED** | Native Mermaid `sequenceDiagram` with `autonumber`. |
| Code, terminal output or stack trace | **STRICTLY PROHIBITED** | Fenced code block with language tag and line numbers. |
| Spreadsheet or data table | **STRICTLY PROHIBITED** | Markdown table or CSV appendix. |
| Mathematical formula | **STRICTLY PROHIBITED** | LaTeX `$$...$$`, inline `$...$`. |
| Decorative AI art, stock photography | **STRICTLY PROHIBITED** | Delete entirely; zero inclusion. |

---

## 1. When Visuals / Images Are Strictly REQUIRED

Visual inclusion is mandatory when non-textual spatial, geometric, or continuous waveform information cannot be conveyed in prose or algebraic tables without catastrophic loss of fidelity:

### 1. Spatial & Physical Topologies
- **Physical Defect Evidence:** Shear cracks in concrete, PCB solder bridging, component charring, mechanical wear on rotor assemblies, pipeline corrosion.
- **Architectural & Physical Layouts:** Data center cold/hot aisle floor plans, hardware component pinout diagrams, industrial warehouse AGV transit corridors, factory floor sensor placement grids.

### 2. Multi-Dimensional Continuous Waveforms
- **Telemetry Spectrograms:** Audio frequency waterfall plots (MFCC, Mel-spectrograms), RF signal jitter, harmonic vibration spectrums under mechanical resonance.
- **Continuous Thermal & Spatial Heatmaps:** Infrared thermography maps of transformer substations or server exhaust plenums.

### 3. Complex Asynchronous Interaction Flows
- **Distributed Protocol Race Conditions:** Multi-node consensus deadlocks (e.g., Paxos split-brain, Raft leader election flapping, Kafka rebalance storms) where prose fails to illustrate interleaving network packets.
- *Standard Format:* Use **Mermaid `sequenceDiagram`** with `autonumber` and explicit state activation boxes.

### 4. Visual UI/UX & Rendering Glitches
- **Rendering Engine Breakdowns:** Bounding-box collision clipping, font rasterization artifacts, CSS layout wrapping blowouts on specific viewport dimensions.

---

## 2. When Visuals / Images Are Strictly FORBIDDEN (The Anti-Screenshot Trap)

The following practices represent severe diagnostic anti-patterns and are strictly prohibited:

| Prohibited Visual Type | Why It Fails in Diagnostic Notes | Mandatory Textual Replacement |
|---|---|---|
| **Screenshots of Code / IDEs** | Illegible to grep/rg, breaks copy-pasting, destroys Git diff tracking, cannot be tested by CI linters. | Use standard Markdown code blocks with language syntax tags (`python`, `rust`, `cpp`). |
| **Screenshots of Tables / Spreadsheets** | Unsearchable, un-indexable by SQLite/FTS5, destroys accessibility, cannot be joined in SQL. | Use clean Markdown tables or CSV appendices. |
| **Screenshots of Mathematical Formulas** | Blur on high-DPI displays, un-editable, un-parseable by symbolic solvers (SymPy). | Use LaTeX math blocks (`$$...$$` and `$..$`). |
| **Screenshots of Terminal / Console Logs** | Fails extended path discovery, truncates error messages, hides trailing exit codes. | Inline raw log excerpts in fenced text blocks with line numbers. |
| **Decorative AI Concept Art / Stock Photos** | Dilutes information density, communicates corporate fluff, consumes context bandwidth. | **Zero inclusion.** Delete entirely. |

---

## 3. How to Include Images (Technical Standards)

When an image meets the necessity threshold, integrate it following these strict rules:

```mermaid
graph TD
    A[Visual Asset Required?] -->|Yes| B{Is it a Schematic or Flow?}
    B -->|Yes| C[Generate Vector Mermaid / SVG<br/>Inline in Markdown]
    B -->|No: Photographic / Sensor| D[Export Compressed WebP / PNG<br/>Store in Local Assets Directory]
    D --> E[Embed with Relative Path & Hash<br/>`assets/fig-01-pcb-bridge.webp`]
    E --> F[Add Mandatory Triple Annotations:<br/>1. Forensic Caption<br/>2. Coordinate Callouts<br/>3. Text-Only Fallback]
```

### 1. Format Hierarchy: Vector First
1. **First Choice:** Native **Mermaid** code blocks (rendered client-side; zero external asset dependencies; 100% git-diffable).
2. **Second Choice:** Clean **SVG** vector files stored in `assets/` (infinite resolution, scalable, text searchable).
3. **Third Choice (Photographs / Scans):** Compressed **WebP** or **PNG** at standard 72–150 DPI. Never store raw uncompressed 50MB BMP/TIFF files in repository sync roots.

### 2. Storage & Canonical Pathing
- Never embed raw inline Base64 strings (`data:image/png;base64,...`) into markdown files. Base64 strings bloat file size by 33%, destroy terminal readability, and clog Dropbox sync indexers.
- Store image assets in a dedicated `assets/` subfolder adjacent to the note or in the global estate directory `C:\Users\aniru\Downloads\Mitra Artifacts\assets\`.
- Use deterministic semantic filenames: `[node-id]-fig-[index]-[description].[ext]`  
  *(Example: `qn-robot-tremor-fig-01-oscilloscope-trace.webp`)*.

### 3. The Mandatory Triple-Annotation Requirement

Every embedded image must include three components:
1. **Forensic Caption:** States what the image *proves*, not just what it shows.
2. **Bounding Box / Coordinate Callouts:** Explicit visual anchors directing the reader to the critical evidence.
3. **Text-Only Fallback Section:** A 1–2 sentence complete summary of the visual finding so that a reader in a plain terminal CLI or an LLM agent without vision capabilities suffers zero context loss.

#### Complete Markdown Example:

```markdown
![Oscilloscope Trace of Motor Resolver Phase Jitter](assets/qn-robot-tremor-fig-01-oscilloscope-trace.webp)
*Figure 1.1: High-frequency ringing on motor resolver line during end-effector tremor event (2026-10-23).*

**Visual Callouts & Bounding Coordinates:**
- `[Callout A (x: 420px, y: 180px)]`: 42.4V peak-to-peak overshoot ringing exceeding maximum gate breakdown rating ($V_{max} = 35V$).
- `[Callout B (x: 610px, y: 310px)]`: Harmonic ringdown frequency measured at $14.2 \text{ MHz}$, indicating missing RC snubber damping.

> **Text-Only Operational Fallback:**  
> The oscilloscope trace validates that the end-effector tremor is caused by electrical gate driver resonance ($14.2\text{ MHz}$ ringing at $42.4\text{ V}$ overshoot) rather than mechanical bearing wear. Remediate by installing a $10\,\Omega$ gate resistor and $1.5\text{ nF}$ snubber capacitor.
```
