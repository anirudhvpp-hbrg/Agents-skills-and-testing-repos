//! MITRA estate records (generated). Add serde = { features = ["derive"] } to use them.

use serde::{Deserialize, Serialize};

/// One learning, appended to 10 Memory/events/<device>/<date>.jsonl (the source of truth).
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct MemoryEvent {
    /// position in this device's log
    pub seq: i64,
    /// when
    pub ts: String,
    /// which device wrote it
    pub device: String,
    /// add | reinforce | supersede | forget | answer
    pub op: String,
    /// atom | preference | decision | heuristic | procedure | episode | open_loop | scar | concept
    pub kind: String,
    /// e.g. enterprise-learning-design
    pub domain: String,
    /// the memory in one sentence
    pub text: String,
    /// session id, file or person
    pub source: String,
    /// 0..1
    pub confidence: f64,
    /// hash of the previous event
    pub prev: String,
    /// sha256(prev + event)
    pub hash: String,
}

/// A Markdown card in 20 Codex, 30 Meetings or 40 Agents: front matter plus sections.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct Card {
    /// person | organization | project | domain | meeting | agent
    pub type: String,
    /// display name
    pub name: String,
    /// other names, initials, emails
    pub aliases: Vec<String>,
    /// free tags
    pub tags: Vec<String>,
    /// names of related cards
    pub links: Vec<String>,
    /// last change
    pub updated: String,
    /// how sure MITRA is of the card overall
    pub confidence: f64,
    /// heading → body
    pub sections: std::collections::BTreeMap<String, String>,
}

/// One session or job, appended to 70 Sessions/ledger/<device>/<YYYY-MM>.jsonl.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct LedgerEntry {
    /// when it ended
    pub ts: String,
    /// where
    pub device: String,
    /// session id
    pub session: String,
    /// chat | automation | kernel
    pub kind: String,
    /// the project card it maps to
    pub project: String,
    /// build | fix | research | write | deck | data | review | explain | …
    pub chat_type: String,
    /// model label
    pub model: String,
    /// input + output tokens
    pub tokens: i64,
    /// cost
    pub usd: f64,
    /// tools used
    pub tools: Vec<String>,
    /// completed | corrected | failed | …
    pub outcome: String,
    /// one line
    pub summary: String,
}

/// Something MITRA could not resolve and asks you about (30 Meetings/QUESTIONS.md).
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct Question {
    /// short id
    pub id: String,
    /// when
    pub asked: String,
    /// a person, term or project
    pub about: String,
    /// the question
    pub question: String,
    /// where it came up
    pub context: String,
    /// your answer, when given
    pub answer: String,
}

/// A question you wrote, with the facts a right answer must contain.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct GoldenCase {
    /// short id
    pub id: String,
    /// the question
    pub question: String,
    /// facts
    pub expect: Vec<String>,
    /// grouping
    pub category: String,
    /// when
    pub added: String,
}
