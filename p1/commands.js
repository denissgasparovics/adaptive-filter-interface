"use strict";

const ADD_EMPLOYEE_EXAMPLE = "Piemērs: pievienot Anna Ozola | IT";
const DELETE_EMPLOYEE_EXAMPLE = "Piemērs: dzest 2";

function parseCommand(input) {
    const [command = "", ...words] = input.trim().split(/\s+/u);
    const argumentsText = words.join(" ");

    switch (command.toLowerCase()) {
        case "pievienot": {
            const fields = argumentsText.split("|").map(field => field.trim());
            const [name, department] = fields;
            if (fields.length !== 2 || !name || !department) {
                return { error: "Norādiet darbinieka vārdu un nodaļu, atdalot tos ar |.", example: ADD_EMPLOYEE_EXAMPLE };
            }
            return { operation: { operator: "PIEVIENOT", operand1: name, operand2: department } };
        }
        case "saraksts":
            if (argumentsText) {
                return { error: "Komandai saraksts nav parametru.", example: "Piemērs: saraksts" };
            }
            return { showList: true };
        case "dzest":
        case "dzēst": {
            const id = Number(argumentsText);
            if (!/^\d+$/u.test(argumentsText) || !Number.isSafeInteger(id) || id < 1) {
                return { error: "Norādiet pozitīvu veselu darbinieka numuru.", example: DELETE_EMPLOYEE_EXAMPLE };
            }
            return { operation: { operator: "DZEST", operand1: id, operand2: null } };
        }
        default:
            return {
                error: command ? "Komanda nav atpazīta." : "Ievadiet komandu.",
                example: "Pieejamās komandas: pievienot, saraksts, dzest.",
            };
    }
}

class EmployeeRegister {
    #employees = [];
    #history = [];
    #nextId = 1;
    #macro = [];
    #recording = null;

    get employees() {
        return this.#employees.slice();
    }

    get canUndo() {
        return this.#history.length > 0 && !this.isRecording;
    }

    get isRecording() {
        return this.#recording !== null;
    }

    get macroSize() {
        return this.#macro.length;
    }

    get recordingSize() {
        return this.#recording?.length ?? 0;
    }

    executeCommand(input) {
        const command = parseCommand(input);
        if (!command.operation) {
            return command;
        }

        const result = this.#executeOperation(command.operation);
        if (!result.error && this.isRecording) {
            this.#recording.push(command.operation);
        }
        return result;
    }

    #executeOperation(operation) {
        const { operator, operand1, operand2 } = operation;
        if (operator === "PIEVIENOT") {
            const employee = { id: this.#nextId++, name: operand1, department: operand2 };
            this.#employees.push(employee);
            this.#history.push({ operator, id: employee.id });
            return { message: `Pievienots darbinieks Nr. ${employee.id}.` };
        }

        const index = this.#employees.findIndex(employee => employee.id === operand1);
        if (index === -1) {
            return {
                error: `Darbinieks ar numuru ${operand1} nav atrasts.`,
                example: "Ievadiet saraksts, lai pārbaudītu pieejamos numurus.",
            };
        }

        const [employee] = this.#employees.splice(index, 1);
        this.#history.push({ operator, employee, index });
        return { message: `Dzēsts darbinieks Nr. ${employee.id}.` };
    }

    undo() {
        if (!this.canUndo) {
            return { error: "Pašlaik nav pieejamas atsaucamas darbības." };
        }
        const change = this.#history.pop();
        if (change.operator === "PIEVIENOT") {
            const index = this.#employees.findIndex(employee => employee.id === change.id);
            this.#employees.splice(index, 1);
            return { message: `Atsaukta darbinieka Nr. ${change.id} pievienošana.` };
        }

        this.#employees.splice(change.index, 0, change.employee);
        return { message: `Atjaunots darbinieks Nr. ${change.employee.id}.` };
    }

    startRecording() {
        this.#recording = [];
        return { message: "Makro ieraksts sākts. Izpildiet vismaz divas pievienošanas vai dzēšanas darbības." };
    }

    finishRecording() {
        if (this.recordingSize < 2) {
            return { error: "Makro vajag vismaz divas darbības. Turpiniet ierakstu." };
        }
        this.#macro = this.#recording;
        this.#recording = null;
        return { message: `Makro saglabāts. Darbību skaits: ${this.macroSize}.` };
    }

    runMacro() {
        if (this.isRecording || this.macroSize === 0) {
            return { error: "Makro pašlaik nevar palaist." };
        }

        for (const [index, operation] of this.#macro.entries()) {
            const result = this.#executeOperation(operation);
            if (result.error) {
                return {
                    error: `Makro apturēts ${index + 1}. solī. ${result.error}`,
                    example: index > 0 ? `Pabeigtie soļi: ${index}. Tos var atsaukt pa vienam.` : "",
                };
            }
        }

        return { message: `Makro izpildīts. Pabeigtie soļi: ${this.macroSize}.` };
    }
}
