// Package http contains inbound HTTP handlers (see architecture-patterns.md §Package Structure).
package http

import "net/http"

// Healthz responds 200 OK — used to illustrate inbound handler layout, not a real health check.
func Healthz(w http.ResponseWriter, r *http.Request) {
	w.WriteHeader(http.StatusOK)
	_, _ = w.Write([]byte("ok"))
}
