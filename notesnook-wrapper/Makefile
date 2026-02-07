PKG_ID := notesnook
PKG_VERSION := 3.3.8
TS_FILES := $(shell find ./ -name "*.ts")

# Determine architecture
ifeq ($(shell uname -m),x86_64)
	ARCH := x86_64
else ifeq ($(shell uname -m),aarch64)
	ARCH := aarch64
else ifeq ($(shell uname -m),arm64)
	ARCH := aarch64
endif

all: $(PKG_ID).s9pk

$(PKG_ID).s9pk: manifest.yaml instructions.md icon.png docker-images/$(ARCH).tar
	start-sdk pack

docker-images/$(ARCH).tar: Dockerfile docker_entrypoint.sh nginx.conf supervisord.conf
	mkdir -p docker-images
	docker buildx build --tag start9/$(PKG_ID)/main:$(PKG_VERSION) --platform=linux/$(ARCH) -o type=docker,dest=docker-images/$(ARCH).tar .

clean:
	rm -rf docker-images
	rm -f $(PKG_ID).s9pk
