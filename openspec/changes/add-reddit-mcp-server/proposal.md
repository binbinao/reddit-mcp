# Change: Add Reddit MCP Server

## Why
Enable AI assistants to interact with Reddit data programmatically through a Model Context Protocol (MCP) server. This will allow LLMs to fetch Reddit posts, comments, subreddit information, and user data to provide comprehensive answers about Reddit content, trends, and community discussions.

## What Changes
- **NEW**: Create a Reddit MCP server using Python and PRAW (Python Reddit API Wrapper)
- **NEW**: Implement OAuth-based authentication with client_id, client_secret, and user credentials
- **NEW**: Provide tools for reading Reddit data (posts, comments, subreddits, users)
- **NEW**: Support search functionality across Reddit
- **NEW**: Implement proper error handling and rate limit awareness

**NOTE**: This is a read-only implementation to start with. Write operations (posting, commenting) will be added in a future change due to security considerations and the need for additional safeguards.

## Impact
- **Affected specs**: New spec: `reddit-client`
- **Tech stack**: Python, PRAW, MCP Python SDK, Pydantic
- **Key files**:
  - `src/reddit_mcp_server.py` - Main MCP server implementation
  - `requirements.txt` - Dependencies (mcp, praw, pydantic)
  - `.env.example` - Environment variable template
- **External dependencies**: Reddit API (OAuth2 authentication required)
- **Security considerations**:
  - Credentials must be stored securely (environment variables)
  - No write operations in initial implementation
  - Rate limiting must be respected to avoid API abuse
- **Deployment considerations**:
  - Users need to register a Reddit app to get client_id and client_secret
  - Configuration via environment variables
  - Stdio transport for MCP communication

## Success Criteria
- MCP server starts without errors
- Authentication works with valid Reddit credentials
- Tools return well-formatted JSON/Markdown responses
- Rate limits are handled gracefully
- Documentation guides users through app registration and setup
