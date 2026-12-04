# ChatGPT and Codex pilot

The OpenAI package is an independent, offline-only pilot. The Microsoft Copilot skill and plugin are unchanged. No MCP server, Dataverse credentials, or native writes are included.

## Build and test

From the repository root run `python package.py`. The output is `dist/dynamics-demo-openai-plugin.zip`, using the portable Agent Plugins manifest. Extract it into a plugin folder for local testing. Use Plugin Creator in ChatGPT Work or Codex to register that folder in a personal marketplace, then install it from the local source in the desktop app. See [OpenAI packaging instructions](https://developers.openai.com/plugins/build/plugins). Availability depends on the account and host.

Try: “Create a Dynamics 365 demo for https://example.com.” Verify that generated data are fictional, source evidence is separated from assumptions, and the archive can be downloaded. Test a native deployment request and verify that it is declined as unsupported. Test with Python execution unavailable and verify that no file creation is claimed.

The existing GitHub Releases workflow does not yet publish this third archive. Public directory submission and installation in a live ChatGPT host have not been verified. See [OpenAI submission instructions](https://developers.openai.com/plugins/deploy/submission).

## Later native integration

A separately reviewed remote MCP integration would require verified Dataverse capabilities, Microsoft Entra authorization, independently verified sandbox identity, least-privilege scopes, explicit plan approval, readback, failure handling and tenant acceptance tests. Do not enable native writes merely by connecting an MCP server. Marketing publishing, sending and automatic activation are excluded.
