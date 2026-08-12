// Package domain illustrates the domain layer layout — pure Go, no framework/driver imports
// (see architecture-patterns.md §Package Structure). This file is a placeholder, not business logic.
package domain

// Example is a placeholder aggregate illustrating domain struct shape (unexported fields,
// exported constructor, business-action-named methods).
type Example struct {
	id     string
	status string
}

// NewExample constructs an Example in its initial state.
func NewExample(id string) *Example {
	return &Example{id: id, status: "PENDING"}
}

func (e *Example) ID() string     { return e.id }
func (e *Example) Status() string { return e.status }
