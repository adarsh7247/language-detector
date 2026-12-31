import { useState } from "react";
import { detectLanguage } from "./api";
import { motion, AnimatePresence } from "framer-motion";
import {
  Sparkles,
  Languages,
  Loader2,
  CheckCircle2,
  AlertCircle,
  Info,
  X,
} from "lucide-react";

// 22 languages. This list is correct only with a model trained
// by the updated train_model.py, which keeps Chinese and Japanese.
const SUPPORTED_LANGUAGES = [
  "Arabic", "Chinese", "Dutch", "English", "Estonian", "French",
  "Hindi", "Indonesian", "Japanese", "Korean", "Latin", "Persian",
  "Portuguese", "Pushto", "Romanian", "Russian", "Spanish", "Swedish",
  "Tamil", "Thai", "Turkish", "Urdu",
];

const LanguageIdentifier = () => {
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [showLangList, setShowLangList] = useState(false);

  // Identify Language (Backend Call)
  // The backend returns { language, uncertain }.
  const handleIdentify = async () => {
    if (!text.trim() || loading) return;

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const data = await detectLanguage(text);
      setResult(data);
    } catch (err) {
      setResult(null);
      setError("Failed to identify language. Is the backend running?");
    } finally {
      setLoading(false);
    }
  };

  const handleTextChange = (event) => {
    setText(event.target.value);
    // The old result belongs to the old text, so clear it at once.
    setResult(null);
    setError(null);
  };

  // =====================  UI STYLES  =====================
  const styles = {
    container: {
      minHeight: "100vh",
      width: "100%",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      background: "#f4f6f8",
      fontFamily: '"Segoe UI", sans-serif',
      padding: "20px",
      boxSizing: "border-box",
    },
    card: {
      width: "100%",
      maxWidth: "560px",
      background: "#ffffff",
      borderRadius: "16px",
      border: "1px solid #e2e8f0",
      boxShadow: "0 10px 30px rgba(15, 23, 42, 0.08)",
      padding: "36px",
      color: "#1e293b",
      position: "relative",
      boxSizing: "border-box",
    },
    iconWrapper: {
      display: "inline-flex",
      alignItems: "center",
      justifyContent: "center",
      width: "56px",
      height: "56px",
      borderRadius: "14px",
      background: "#ecfdf5",
      color: "#0f766e",
      marginBottom: "14px",
    },
    title: {
      textAlign: "center",
      fontSize: "30px",
      fontWeight: "800",
      margin: "0 0 6px",
    },
    subtitle: {
      textAlign: "center",
      color: "#64748b",
      margin: "0 0 18px",
    },
    langButton: {
      display: "inline-flex",
      alignItems: "center",
      gap: "6px",
      background: "#ffffff",
      border: "1px solid #cbd5e1",
      padding: "7px 14px",
      borderRadius: "999px",
      color: "#334155",
      cursor: "pointer",
      fontSize: "14px",
    },
    textarea: {
      width: "100%",
      height: "150px",
      background: "#f8fafc",
      border: "1px solid #cbd5e1",
      borderRadius: "12px",
      padding: "15px",
      color: "#1e293b",
      fontSize: "16px",
      marginBottom: "16px",
      resize: "vertical",
      boxSizing: "border-box",
      fontFamily: "inherit",
    },
    button: {
      width: "100%",
      padding: "15px",
      border: "none",
      borderRadius: "12px",
      background: text.trim() ? "#0f766e" : "#cbd5e1",
      color: "#ffffff",
      fontSize: "17px",
      fontWeight: "600",
      cursor: text.trim() && !loading ? "pointer" : "not-allowed",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      gap: "10px",
    },
    resultBox: {
      marginTop: "24px",
      background: "#ecfdf5",
      border: "1px solid #a7f3d0",
      padding: "18px",
      borderRadius: "12px",
      display: "flex",
      alignItems: "center",
      gap: "14px",
    },
    uncertainBox: {
      marginTop: "24px",
      background: "#fffbeb",
      border: "1px solid #fde68a",
      padding: "18px",
      borderRadius: "12px",
      display: "flex",
      alignItems: "center",
      gap: "14px",
    },
    errorBox: {
      marginTop: "24px",
      background: "#fef2f2",
      border: "1px solid #fecaca",
      padding: "18px",
      borderRadius: "12px",
      display: "flex",
      alignItems: "center",
      gap: "12px",
      color: "#991b1b",
    },
    modalOverlay: {
      position: "absolute",
      inset: 0,
      background: "rgba(15, 23, 42, 0.45)",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      borderRadius: "16px",
      zIndex: 10,
      padding: "16px",
      boxSizing: "border-box",
    },
    modalContent: {
      background: "#ffffff",
      padding: "22px",
      width: "100%",
      maxHeight: "90%",
      overflowY: "auto",
      borderRadius: "14px",
      color: "#1e293b",
      position: "relative",
      boxSizing: "border-box",
    },
    closeButton: {
      position: "absolute",
      right: "14px",
      top: "14px",
      background: "none",
      border: "none",
      color: "#64748b",
      cursor: "pointer",
      padding: "4px",
    },
    langGrid: {
      display: "grid",
      gridTemplateColumns: "repeat(2, 1fr)",
      gap: "10px",
    },
    langItem: {
      padding: "9px",
      background: "#f1f5f9",
      textAlign: "center",
      borderRadius: "8px",
      fontSize: "14px",
    },
  };
  // ========================================================

  return (
    <div style={styles.container}>
      <motion.div
        initial={{ scale: 0.97, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        style={styles.card}
      >
        {/* Header */}
        <div style={{ textAlign: "center", marginBottom: "22px" }}>
          <div style={styles.iconWrapper}>
            <Languages size={30} />
          </div>

          <h1 style={styles.title}>Language Detector</h1>
          <p style={styles.subtitle}>Paste text to identify its language</p>

          <button
            type="button"
            onClick={() => setShowLangList(true)}
            style={styles.langButton}
          >
            <Info size={15} />
            View supported languages ({SUPPORTED_LANGUAGES.length})
          </button>
        </div>

        {/* Textbox */}
        <textarea
          style={styles.textarea}
          placeholder="Type some text..."
          aria-label="Text to identify"
          value={text}
          onChange={handleTextChange}
        />

        {/* Button */}
        <motion.button
          type="button"
          whileHover={text.trim() && !loading ? { scale: 1.01 } : {}}
          whileTap={text.trim() && !loading ? { scale: 0.99 } : {}}
          style={styles.button}
          disabled={!text.trim() || loading}
          onClick={handleIdentify}
        >
          {loading ? <Loader2 className="animate-spin" /> : <Sparkles />}
          {loading ? "Analyzing..." : "Identify Language"}
        </motion.button>

        {/* RESULT */}
        <AnimatePresence>
          {result && !result.uncertain && (
            <motion.div
              key="detected"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 10 }}
              style={styles.resultBox}
              aria-live="polite"
            >
              <CheckCircle2 size={30} color="#0f766e" />
              <div>
                <small style={{ color: "#64748b" }}>Detected</small>
                <h2 style={{ margin: 0 }}>{result.language}</h2>
              </div>
            </motion.div>
          )}

          {result && result.uncertain && (
            <motion.div
              key="uncertain"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 10 }}
              style={styles.uncertainBox}
              aria-live="polite"
            >
              <AlertCircle size={30} color="#b45309" />
              <div>
                <small style={{ color: "#92400e" }}>Not sure</small>
                <h2 style={{ margin: 0, fontSize: "20px" }}>
                  Uncertain — enter more text
                </h2>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* ERROR */}
        {error && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            style={styles.errorBox}
            role="alert"
          >
            <AlertCircle size={22} />
            <span>{error}</span>
          </motion.div>
        )}

        {/* Supported Languages Modal */}
        <AnimatePresence>
          {showLangList && (
            <motion.div
              style={styles.modalOverlay}
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setShowLangList(false)}
            >
              <motion.div
                style={styles.modalContent}
                initial={{ scale: 0.96 }}
                animate={{ scale: 1 }}
                exit={{ scale: 0.96 }}
                onClick={(event) => event.stopPropagation()}
              >
                <button
                  type="button"
                  aria-label="Close supported languages"
                  onClick={() => setShowLangList(false)}
                  style={styles.closeButton}
                >
                  <X size={20} />
                </button>

                <h3 style={{ marginTop: 0 }}>
                  Supported Languages ({SUPPORTED_LANGUAGES.length})
                </h3>
                <div style={styles.langGrid}>
                  {SUPPORTED_LANGUAGES.map((lang) => (
                    <div key={lang} style={styles.langItem}>
                      {lang}
                    </div>
                  ))}
                </div>
              </motion.div>
            </motion.div>
          )}
        </AnimatePresence>
      </motion.div>
    </div>
  );
};

export default LanguageIdentifier;