let secretNumber = Math.floor(Math.random() * 100) + 1;
let attempts = 0;

function checkGuess() {
    const userGuess = parseInt(document.getElementById('guessInput').value);
    attempts++;

    if (userGuess === secretNumber) {
        document.getElementById('result').innerHTML = `Glückwunsch du hast die Zahl ${secretNumber} in ${attempts} Versuchen erraten.`;
        document.getElementById('guessInput').disabled = true;
        document.getElementById('submitBtn').disabled = true;
    } else if (userGuess < secretNumber) {
        document.getElementById('result').innerHTML = 'Zu niedrig! Probiere es nocheinmal.';
    } else {
        document.getElementById('result').innerHTML = 'Zu hoch! Probiere es nocheinmal.';
    }
}