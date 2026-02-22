#!/usr/bin/env deno run --allow-all

const CONFIG_PATH = "/data/config.json";

const SPEC = {
  type: "object",
  properties: {
    "instance-name": {
      type: "string",
      name: "Instance Name",
      description: "The name of your Notesnook instance.",
      default: "My Notesnook",
      nullable: false
    },
    "api-secret": {
      type: "string",
      name: "API Secret",
      description: "A secret key for the API.",
      nullable: false,
      masked: true
    },
    "disable-signups": {
      type: "boolean",
      name: "Disable Signups",
      description: "Prevent new users from signing up.",
      default: false
    },
    "smtp": {
      type: "object",
      name: "SMTP Settings",
      description: "Settings for sending emails.",
      properties: {
        "host": { type: "string", name: "SMTP Host", nullable: true },
        "port": { type: "number", name: "SMTP Port", nullable: true },
        "username": { type: "string", name: "SMTP Username", nullable: true },
        "password": { type: "string", name: "SMTP Password", nullable: true, masked: true }
      }
    }
  }
};

async function get() {
  let currentConfig = null;
  try {
    const content = await Deno.readTextFile(CONFIG_PATH);
    currentConfig = JSON.parse(content);
  } catch (e) {
    // Generate initial config
    currentConfig = {
      "instance-name": "My Notesnook",
      "api-secret": crypto.randomUUID().replace(/-/g, ""),
      "disable-signups": false,
      "smtp": {
        "host": null,
        "port": null,
        "username": null,
        "password": null
      }
    };
  }

  console.log(JSON.stringify({ spec: SPEC, config: currentConfig }));
}

async function set() {
  const input = await Deno.readTextFile("/dev/stdin");
  const newConfig = JSON.parse(input);

  await Deno.writeTextFile(CONFIG_PATH, JSON.stringify(newConfig, null, 2));

  // Return any success indicator
  console.log(JSON.stringify({ signal: "SIGTERM" })); // Optional: signal OS to restart service
}

const action = Deno.args[0];
if (action === "get") {
  await get();
} else if (action === "set") {
  await set();
}
