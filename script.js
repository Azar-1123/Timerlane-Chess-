const PIECES = {
  p: "♟", r: "♜", n: "♞", b: "♝", q: "♛", k: "♚",
  P: "♙", R: "♖", N: "♘", B: "♗", Q: "♕", K: "♔",
};

const boardEl = document.getElementById("board");
const statusEl = document.getElementById("status");
const turnEl = document.getElementById("turnDisplay");
const moveListEl = document.getElementById("moveList");
const whiteClockEl = document.getElementById("whiteClock");
const blackClockEl = document.getElementById("blackClock");
const newGameBtn = document.getElementById("newGameBtn");
const flipBoardBtn = document.getElementById("flipBoardBtn");

const game = new Chess();
let selectedSquare = null;
let legalTargets = [];
let whiteTime = 5 * 60;
let blackTime = 5 * 60;
let boardFlipped = false;
let timerId = null;

function formatTime(seconds) {
  const m = Math.floor(seconds / 60).toString().padStart(2, "0");
  const s = (seconds % 60).toString().padStart(2, "0");
  return `${m}:${s}`;
}

function updateClocks() {
  whiteClockEl.textContent = formatTime(whiteTime);
  blackClockEl.textContent = formatTime(blackTime);
  whiteClockEl.classList.toggle("active", game.turn() === "w");
  blackClockEl.classList.toggle("active", game.turn() === "b");
}

function startTimer() {
  clearInterval(timerId);
  timerId = setInterval(() => {
    if (game.isGameOver()) return;
    if (game.turn() === "w") whiteTime--; else blackTime--;
    if (whiteTime <= 0 || blackTime <= 0) {
      clearInterval(timerId);
      const winner = whiteTime <= 0 ? "Black" : "White";
      statusEl.textContent = `Time over. ${winner} wins!`;
    }
    updateClocks();
  }, 1000);
}

function getSquareColor(rankIndex, fileIndex) {
  return (rankIndex + fileIndex) % 2 === 0 ? "light" : "dark";
}

function squareList() {
  const files = ["a", "b", "c", "d", "e", "f", "g", "h"];
  const ranks = [8, 7, 6, 5, 4, 3, 2, 1];
  const squares = [];
  for (const rank of ranks) {
    for (const file of files) squares.push(`${file}${rank}`);
  }
  return boardFlipped ? squares.reverse() : squares;
}

function clearSelection() {
  selectedSquare = null;
  legalTargets = [];
}

function renderMoves() {
  const history = game.history();
  moveListEl.innerHTML = "";
  for (let i = 0; i < history.length; i += 2) {
    const li = document.createElement("li");
    li.textContent = `${history[i]} ${history[i + 1] || ""}`.trim();
    moveListEl.appendChild(li);
  }
}

function updateStatus() {
  const turn = game.turn() === "w" ? "White" : "Black";
  turnEl.textContent = `${turn} to move`;

  if (game.isCheckmate()) {
    statusEl.textContent = `Checkmate! ${turn === "White" ? "Black" : "White"} wins.`;
  } else if (game.isDraw()) {
    statusEl.textContent = "Draw.";
  } else if (game.isCheck()) {
    statusEl.textContent = `${turn} is in check.`;
  } else {
    statusEl.textContent = "Pick a piece and make a legal move.";
  }
}

function renderBoard() {
  boardEl.innerHTML = "";
  const position = game.board();
  const squares = squareList();

  for (const square of squares) {
    const file = square.charCodeAt(0) - 97;
    const rank = Number(square[1]);
    const rankIndex = 8 - rank;
    const piece = position[rankIndex][file];

    const cell = document.createElement("button");
    cell.type = "button";
    cell.className = `square ${getSquareColor(rankIndex, file)}`;
    cell.dataset.square = square;
    cell.textContent = piece ? PIECES[piece.color === "w" ? piece.type.toUpperCase() : piece.type] : "";

    if (square === selectedSquare) cell.classList.add("selected");
    if (legalTargets.includes(square)) cell.classList.add("legal");

    cell.addEventListener("click", () => onSquareClick(square));
    boardEl.appendChild(cell);
  }

  updateStatus();
  updateClocks();
  renderMoves();
}

function onSquareClick(square) {
  if (game.isGameOver() || whiteTime <= 0 || blackTime <= 0) return;
  const piece = game.get(square);

  if (selectedSquare && legalTargets.includes(square)) {
    game.move({ from: selectedSquare, to: square, promotion: "q" });
    clearSelection();
    renderBoard();
    return;
  }

  if (!piece || piece.color !== game.turn()) {
    clearSelection();
    renderBoard();
    return;
  }

  selectedSquare = square;
  legalTargets = game.moves({ square, verbose: true }).map((m) => m.to);
  renderBoard();
}

function resetGame() {
  game.reset();
  clearSelection();
  whiteTime = 5 * 60;
  blackTime = 5 * 60;
  renderBoard();
}

newGameBtn.addEventListener("click", resetGame);
flipBoardBtn.addEventListener("click", () => {
  boardFlipped = !boardFlipped;
  renderBoard();
});

renderBoard();
startTimer();
