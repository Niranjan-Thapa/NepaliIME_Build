# macOS Phonetic Nepali Input Method Engine (IME)

A lightweight, high-performance predictive phonetic Nepali input method for macOS. It utilizes an optimized SQLite backend combined with a custom Swift IMKInputController architecture to handle both predictive frequency-sorted dictionary matching and algorithmic syllable fallbacks.

## 🚀 Features
- **Optimized SQLite Backend:** Compact 35 MB engine dictionary supporting prefix-matching (`LIKE 'input%'`) sorted by usage frequency.
- **English Pass-Through Mode:** Quickly toggle typing contexts using the `Caps Lock` key.
- **Smart Candidate Window:** Native single-column scrolling implementation supporting keyboard arrow-key navigation and direct numerical selection.
- **Algorithmic Fallback:** Syllable-parsing fallback engine for unindexed words.

---

## 🛠️ Project Structure
- `InputController.swift`: Intercepts system key events and routes candidate window logic via InputMethodKit.
- `PhoneticEngine.swift`: Dictates scoring hierarchy between database predictions and fallback translations.
- `DatabaseManager.swift`: High-performance SQLite database reading configuration.
- `optimize_db.py`: Python script used to aggregate, filter (character length cap), and compress (`VACUUM`) real-world typing datasets.

---

## 📋 To-Do List & Future Enhancements

### Phase 1: UX & Input Fluidity
- [ ] **Backspace Re-edit Loop:** Implement tracking for the last committed English string so hitting Backspace immediately reverts a committed word back into its editable Roman components.
- [ ] **Punctuation Auto-Commit:** Automatically commit the top candidate selection when symbols like `?`, `.`, or `,` are typed.
- [ ] **Direct Native Spacebar Adjustments:** Double-check edge-case cursor positioning changes across specific native applications (e.g., Notes vs Microsoft Word).

### Phase 2: Dynamic Customization
- [ ] **User Dictionary Adaptation:** Shift `DatabaseManager` to read/write mode from the user's local App Support folder.
- [ ] **Dynamic Frequency Learning:** Implement a `learn()` mechanism to increment matching row weights when a user explicitly commits specific words, forcing personalized slang and frequently used vocabulary to rise to the top.
- [ ] **Custom Transliteration Lexicon Expansion:** Build an automated ingestion pipeline for updating local data assets.