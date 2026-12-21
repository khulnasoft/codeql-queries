package test

import (
	"database/sql"
	"fmt"
	"net/http"
	"os"
)

func direct(db *sql.DB, req *http.Request) {
	query := "SELECT * FROM users WHERE name = '" + req.FormValue("name") + "'"
	db.Query(query)
}

func formatted(db *sql.DB, req *http.Request) {
	query := fmt.Sprintf("SELECT * FROM users WHERE id = %s", req.URL.Query().Get("id"))
	db.QueryContext(req.Context(), query)
}

func helper(db *sql.DB, value string) {
	query := "DELETE FROM users WHERE name = '" + value + "'"
	db.Exec(query)
}

func throughHelper(db *sql.DB, req *http.Request) {
	helper(db, req.URL.Query().Get("name"))
}

func constant(db *sql.DB) {
	db.Query("SELECT * FROM users")
}

func parameterized(db *sql.DB, req *http.Request) {
	db.Query("SELECT * FROM users WHERE name = ?", req.URL.Query().Get("name"))
}

func execAlternative(db *sql.DB, req *http.Request) {
	db.ExecContext(req.Context(), "UPDATE users SET name = '"+req.URL.Query().Get("name")+"'")
}

func fromEnv(db *sql.DB) {
	query := "SELECT * FROM users WHERE name = '" + os.Getenv("USER_NAME") + "'"
	db.Query(query)
}
