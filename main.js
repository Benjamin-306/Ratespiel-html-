//Main variable declaration
const guessInput = document.getElementById('guessInput')
const result = document.getElementById('result')
const submitBtn = document.getElementById('submitBtn')
console.log("Declared main variables")


//Generation of number to guess
let secretNumber = Math.floor(Math.random() * 100) + 1;
let attempts = 0;
console.log("Generated secret number")


//focus on guessInput
guessInput.focus()
console.log("Put focus on input")


//Shortcut Enter to submit
document.addEventListener("keydown", function(event){
    if (event.key === "Enter") {
        event.preventDefault();
        checkGuess()
        console.log("Catched shortcut");
    }
})


//checkGuess function
function checkGuess() {
    const userGuess = parseInt(document.getElementById('guessInput').value);
    attempts++
    console.log("Declared function variables")

    if (userGuess === secretNumber) {
        result.innerHTML = `Glückwunsch du hast die Zahl ${secretNumber} in ${attempts} Versuchen erraten.`;
        guessInput.disabled = true;
        submitBtn.disabled = true;
        console.log("Noticed right number")
    } else if (userGuess < secretNumber) {
        result.innerHTML = 'Zu niedrig! Probiere es nocheinmal.';
        guessInput.value = "";
        guessInput.focus()
        console.log("Noticed too low number")
    } else {
        result.innerHTML = 'Zu hoch! Probiere es nocheinmal.';
        guessInput.value = "";
        guessInput.focus()
        console.log("Noticed to high number")
    }
}