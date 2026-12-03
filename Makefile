all: build

preview:
	bundle exec jekyll clean
	bundle exec jekyll serve --future --drafts --unpublished --incremental

build:
	bundle exec jekyll clean
	bundle exec jekyll build --future

# Scaffold a new event from the template, e.g.
#   make event date=2027-01-21 n=2
#   make event date=2027-02-18 type=whitepaper slug=taproot-bip341
type ?= socratic
event:
	@test -n "$(date)" || (echo "usage: make event date=YYYY-MM-DD [n=NUMBER | slug=title-slug] [type=socratic|whitepaper]" && exit 1)
	@$(eval slug ?= $(if $(n),socratic-seminar-$(shell printf '%02d' $(n)),$(type)))
	@$(eval file := _posts/$(date)-$(slug).md)
	@test ! -e $(file) || (echo "$(file) already exists" && exit 1)
	@sed -e 's/^type: socratic .*/type: $(type)/' \
	     -e '$(if $(n),s/Socratic Seminar TODO/Socratic Seminar $(n)/,s/^title: .*/title: "TODO"/)' \
	     _posts/_template.md > $(file)
	@echo "Created $(file). Fill in the TODOs, then remove 'published: false'."

.PHONY: all preview build event
