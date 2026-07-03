let secretNumber = Math.floor(Math.random() * 100) + 1;
let attempts = 0;

document.getElementById('guessInput').focus()


document.addEventListener("keydown", function(event){
    console.log("Check1")
    if (event.key === "Enter") {
        console.log("Check2")
        event.preventDefault();
        checkGuess()
        console.log("Check3");
    }
})

function checkGuess() {
    const userGuess = parseInt(document.getElementById('guessInput').value);
    attempts++

    if (userGuess === secretNumber) {
        document.getElementById('result').innerHTML = `Glückwunsch du hast die Zahl ${secretNumber} in ${attempts} Versuchen erraten.`;
        document.getElementById('guessInput').value = "Gewonnen!";
        document.getElementById('guessInput').disabled = true;
        document.getElementById('submitBtn').disabled = true;
    } else if (userGuess < secretNumber) {
        document.getElementById('result').innerHTML = 'Zu niedrig! Probiere es nocheinmal.';
        document.getElementById('guessInput').value = "";
        document.getElementById('guessInput').focus()
    } else {
        document.getElementById('result').innerHTML = 'Zu hoch! Probiere es nocheinmal.';
        document.getElementById('guessInput').value = "";
        document.getElementById('guessInput').focus()
    }
}