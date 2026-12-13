FROM ubuntu:24.04 AS builder

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        cmake \
        && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY bridge/ bridge/
COPY shared/libs/c/ shared/libs/c/

RUN cmake -S bridge -B build \
    -DCMAKE_BUILD_TYPE=Release

RUN cmake --build build -j$(nproc)


FROM ubuntu:24.04

WORKDIR /app

COPY --from=builder /app/build/bridge ./bridge

CMD ["./bridge"]