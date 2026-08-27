// Load books when page opens
document.addEventListener("DOMContentLoaded", loadBooks);


// Get all books
function loadBooks() {

    fetch("/api/books")
        .then(response => response.json())
        .then(data => {
            displayBooks(data);
        });
}


// Display books
function displayBooks(books) {

    const table = document.getElementById("bookTable");

    table.innerHTML = "";

    books.forEach(book => {

        const row = document.createElement("tr");

        let action = "";

        if (book.status === "Available") {

            action = `
                <button onclick="issueBook(${book.id})">
                    Issue
                </button>
            `;

        } else {

            action = `
                <button onclick="returnBook(${book.id})">
                    Return
                </button>
            `;
        }

        row.innerHTML = `
            <td>${book.id}</td>
            <td>${book.title}</td>
            <td>${book.author}</td>
            <td>${book.category || ""}</td>
            <td>${book.status}</td>
            <td>
                ${action}

                <button onclick="deleteBook(${book.id})">
                    Delete
                </button>
            </td>
        `;

        table.appendChild(row);
    });
}


// Add book
function addBook() {

    const title = document.getElementById("title").value;
    const author = document.getElementById("author").value;
    const category = document.getElementById("category").value;

    fetch("/api/books", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            title: title,
            author: author,
            category: category
        })

    })
    .then(response => response.json())
    .then(data => {

        alert(data.message);

        document.getElementById("title").value = "";
        document.getElementById("author").value = "";
        document.getElementById("category").value = "";

        loadBooks();
    });
}


// Search books
function searchBooks() {

    const keyword =
        document.getElementById("search").value;

    fetch(
        "/api/books/search?keyword=" +
        encodeURIComponent(keyword)
    )
    .then(response => response.json())
    .then(data => {

        displayBooks(data);

    });
}


// Issue book
function issueBook(id) {

    fetch(`/api/books/${id}/issue`, {

        method: "PUT"

    })
    .then(response => response.json())
    .then(data => {

        alert(data.message);

        loadBooks();

    });
}


// Return book
function returnBook(id) {

    fetch(`/api/books/${id}/return`, {

        method: "PUT"

    })
    .then(response => response.json())
    .then(data => {

        alert(data.message);

        loadBooks();

    });
}


// Delete book
function deleteBook(id) {

    if (!confirm("Delete this book?")) {
        return;
    }

    fetch(`/api/books/${id}`, {

        method: "DELETE"

    })
    .then(response => response.json())
    .then(data => {

        alert(data.message);

        loadBooks();

    });
}