# Documentation site

## Purpose

`docs/index.html` is the standalone public page that presents SDLC Lite and its install command.

## Requirements

### Requirement: Theme toggle

The page SHALL follow the system color scheme, let the visitor switch between light and dark, and remember the choice in the browser.

#### Scenario: Return visit

- WHEN a visitor who switched theme reloads the page
- THEN the chosen theme is applied

### Requirement: Copy install command

The page SHALL copy the install command to the clipboard from its Copy button and show `Copied` for a moment.

#### Scenario: Copy

- WHEN the visitor clicks Copy
- THEN the command is in the clipboard and the button later reads `Copy` again
