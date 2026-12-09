"use strict";

const register = new EmployeeRegister();
const commandInput = document.querySelector("#command");
const resultArea = document.querySelector("#result");
const undoButton = document.querySelector("#undo");
const startButton = document.querySelector("#start");
const stopButton = document.querySelector("#stop");
const playButton = document.querySelector("#play");
const macroState = document.querySelector("#macro-state");
const employeeRows = document.querySelector("#employees");
const employeeCount = document.querySelector("#employee-count");
const emptyMessage = document.querySelector("#empty");

function renderEmployees() {
    const employees = register.employees;
    employeeRows.replaceChildren();
    for (const employee of employees) {
        const row = employeeRows.insertRow();
        for (const value of [employee.id, employee.name, employee.department]) {
            row.insertCell().textContent = value;
        }
    }
    employeeCount.textContent = employees.length;
    emptyMessage.hidden = employees.length !== 0;
}

function renderControls() {
    undoButton.disabled = !register.canUndo;
    startButton.disabled = register.isRecording;
    stopButton.disabled = !register.isRecording;
    playButton.disabled = register.isRecording || register.macroSize === 0;

    if (register.isRecording) {
        macroState.textContent = `Notiek ieraksts. Darbību skaits: ${register.recordingSize}.`;
    } else if (register.macroSize > 0) {
        macroState.textContent = `Makro saglabāts. Darbību skaits: ${register.macroSize}.`;
    } else {
        macroState.textContent = "Makro vēl nav saglabāts.";
    }
}

function showResult(result) {
    let message = result.message;
    if (result.showList) {
        const count = register.employees.length;
        message = count === 0 ? "Darbinieku saraksts ir tukšs." : `Darbinieku skaits: ${count}.`;
    }
    if (result.error) {
        message = [result.error, result.example].filter(Boolean).join(" ");
    }

    resultArea.textContent = message;
    resultArea.classList.toggle("error", Boolean(result.error));
    renderEmployees();
    renderControls();
}

document.querySelector("#command-form").addEventListener("submit", event => {
    event.preventDefault();
    const result = register.executeCommand(commandInput.value);
    showResult(result);
    if (!result.error) {
        commandInput.value = "";
    }
    commandInput.focus();
});

undoButton.addEventListener("click", () => showResult(register.undo()));
startButton.addEventListener("click", () => {
    showResult(register.startRecording());
    commandInput.focus();
});
stopButton.addEventListener("click", () => {
    showResult(register.finishRecording());
    commandInput.focus();
});
playButton.addEventListener("click", () => showResult(register.runMacro()));

renderEmployees();
renderControls();
