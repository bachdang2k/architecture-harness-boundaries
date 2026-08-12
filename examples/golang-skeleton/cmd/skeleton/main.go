// Command skeleton is a minimal entrypoint illustrating the layout described in
// docs/agent/golang-kb/dev-kb/architecture-patterns.md. It contains no business logic.
package main

import (
	"log/slog"
	"net/http"
	"os"

	httphandler "github.com/example/golang-skeleton/internal/handler/http"
)

func main() {
	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}

	mux := http.NewServeMux()
	mux.HandleFunc("/healthz", httphandler.Healthz)

	slog.Info("starting server", "port", port)
	if err := http.ListenAndServe(":"+port, mux); err != nil {
		slog.Error("server stopped", "error", err)
		os.Exit(1)
	}
}
