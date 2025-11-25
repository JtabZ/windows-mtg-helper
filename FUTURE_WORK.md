# Future Work & Improvements

This document outlines potential areas for optimization, refactoring, and new features for the MTG Draft Helper application.

## Code Optimization & Refactoring

1.  **Refactor `Overlay` Class**
    *   **Issue:** The `src/overlay.py` file is very large (~3500 lines) and acts as a "God Class", handling UI, business logic, and data orchestration.
    *   **Proposal:** Split `Overlay` into smaller, focused components:
        *   `SettingsWindow`: Handle settings UI and logic.
        *   `StatsWindow`: Manage the deck statistics display.
        *   `DraftMonitor`: Encapsulate the logic for monitoring the draft log and updating state.
        *   `UIManager`: Manage the main window layout and widget instantiation.

2.  **Optimize Data Loading**
    *   **Issue:** `src/dataset.py` uses the standard Python `json` library, which can be slow for large datasets (like 17Lands data).
    *   **Proposal:**
        *   Switch to faster JSON parsers like `ujson` or `orjson`.
        *   Implement data caching using `pickle` to save parsed data structures to disk, reducing startup time on subsequent runs.

3.  **Asynchronous Operations**
    *   **Issue:** The application relies heavily on `root.after` polling and synchronous file I/O, which can cause UI freezes during heavy operations (e.g., downloading sets, reading large logs).
    *   **Proposal:**
        *   Use `asyncio` or `threading` for file I/O operations.
        *   Move the log scanning logic to a separate thread or process to keep the UI responsive.

4.  **Robust Error Handling**
    *   **Issue:** Many parts of the code use generic `try...except Exception` blocks that simply log the error, potentially masking critical issues or making debugging difficult.
    *   **Proposal:** Implement specific exception handling (e.g., `FileNotFoundError`, `JSONDecodeError`) and provide more informative error messages or recovery mechanisms.

## Feature Improvements

1.  **Draft Log History**
    *   **Idea:** Automatically save draft logs to a local "History" folder and allow users to browse and review past drafts within the application.

2.  **Mana Curve Visualization**
    *   **Idea:** Add a real-time visual graph (bar chart) of the mana curve for the user's current deck to assist with curve balancing during the draft.

3.  **Archetype Analysis**
    *   **Idea:** Expand the signal detection feature to identify specific archetypes (e.g., "Blue/Red Spells", "Green/White Counters") based on key cards and synergy, rather than just open colors.

4.  **Custom Set Support (Cube)**
    *   **Idea:** Improve support for custom sets and Cubes by creating a user-friendly interface for importing custom card data JSONs and defining set parameters.

## UI/UX Improvements

1.  **Modern UI Framework**
    *   **Idea:** Migrate the UI from standard `tkinter` to `customtkinter`.
    *   **Benefit:** This would provide a modern, native dark-mode appearance and better-looking widgets with minimal changes to the underlying codebase.
