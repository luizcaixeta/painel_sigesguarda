FROM golang:1.25-alpine AS build

RUN go install github.com/jackc/tern@v1.13.0

FROM alpine:3.22
COPY --from=build /go/bin/tern /usr/local/bin/tern
COPY migrations/ /migrations/

ENTRYPOINT ["tern", "migrate", "--migrations", "/migrations"]
