# Reddit Client MCP Server Specification

This specification defines the Reddit Client MCP server that enables AI assistants to interact with Reddit data through the Model Context Protocol.

## ADDED Requirements

### Requirement: Server Initialization and Authentication
The Reddit MCP server SHALL initialize with OAuth2-based authentication using PRAW, requiring the following credentials:

- `client_id` - Reddit application client ID
- `client_secret` - Reddit application client secret  
- `user_agent` - Descriptive user agent string
- `username` - Reddit username (for script app type)
- `password` - Reddit password (for script app type)

The server SHALL load credentials from environment variables and validate the connection on startup. The server SHALL provide clear error messages if authentication fails, guiding users to check their credentials and Reddit app registration.

#### Scenario: Successful server initialization
- **WHEN** all required environment variables are set with valid Reddit credentials
- **THEN** the server starts without errors and reports connection success

#### Scenario: Missing credentials
- **WHEN** required environment variables are missing
- **THEN** the server SHALL fail to start with a clear error message listing which credentials are missing

#### Scenario: Invalid credentials
- **WHEN** provided credentials are invalid or expired
- **THEN** the server SHALL fail to start with a clear error message suggesting to verify credentials and Reddit app registration

### Requirement: User Profile Access
The MCP server SHALL provide tools to retrieve Reddit user profile information, including:

- Current authenticated user profile
- User karma breakdown by subreddit
- User's recent activity and overview
- Public user profile by username

All user information tools SHALL return both JSON and Markdown formatted responses.

#### Scenario: Get current user profile
- **WHEN** the `get_current_user` tool is called
- **THEN** return the authenticated user's username, karma, account creation date, and profile information in JSON and Markdown formats

#### Scenario: Get user karma breakdown
- **WHEN** the `get_user_karma` tool is called
- **THEN** return karma breakdown by subreddit (link karma, comment karma) in JSON and Markdown formats

#### Scenario: Get public user profile
- **WHEN** the `get_user_overview` tool is called with a valid username
- **THEN** return the user's recent activity, comments, and posts in JSON and Markdown formats

#### Scenario: Invalid username
- **WHEN** the `get_user_overview` tool is called with a non-existent username
- **THEN** return a clear error message indicating the user was not found

### Requirement: Subreddit Data Access
The MCP server SHALL provide tools to retrieve subreddit information and posts, including:

- Subreddit metadata and description
- Posts listings (hot, new, top, rising)
- Subreddit rules
- Pagination support with configurable limits

All subreddit tools SHALL support filtering by post type and sorting options, and return both JSON and Markdown formatted responses.

#### Scenario: Get subreddit information
- **WHEN** the `get_subreddit_info` tool is called with a valid subreddit name
- **THEN** return subreddit name, description, subscriber count, creation date, and rules in JSON and Markdown formats

#### Scenario: Get subreddit posts
- **WHEN** the `get_subreddit_posts` tool is called with a subreddit name and sort type (hot/new/top/rising)
- **THEN** return a list of posts with metadata (title, score, author, URL, timestamp) in JSON and Markdown formats

#### Scenario: Paginate through posts
- **WHEN** the `get_subreddit_posts` tool is called with `limit` and `after` parameters
- **THEN** return the specified number of posts starting from the provided pagination token

#### Scenario: Invalid subreddit
- **WHEN** the `get_subreddit_info` or `get_subreddit_posts` tool is called with a non-existent subreddit
- **THEN** return a clear error message indicating the subreddit was not found

### Requirement: Post and Comment Access
The MCP server SHALL provide tools to retrieve Reddit posts and comments, including:

- Full post details and metadata
- Comment tree for posts
- Search functionality across posts
- Configurable comment depth

All post and comment tools SHALL support both JSON and Markdown formatted responses and handle large comment trees efficiently.

#### Scenario: Get post details
- **WHEN** the `get_post_details` tool is called with a valid post ID
- **THEN** return the post title, content, score, author, subreddit, and metadata in JSON and Markdown formats

#### Scenario: Get post comments
- **WHEN** the `get_post_comments` tool is called with a valid post ID
- **THEN** return the comment tree with configurable depth, including author, score, and timestamp for each comment in JSON and Markdown formats

#### Scenario: Search posts
- **WHEN** the `search_posts` tool is called with a search query and optional subreddit filter
- **THEN** return matching posts with relevance scores and metadata in JSON and Markdown formats

#### Scenario: Invalid post ID
- **WHEN** the `get_post_details` or `get_post_comments` tool is called with an invalid post ID
- **THEN** return a clear error message indicating the post was not found

### Requirement: Error Handling and Rate Limiting
The MCP server SHALL implement robust error handling and respect Reddit's API rate limits:

- Clear, actionable error messages for all failure scenarios
- Automatic retry with exponential backoff for rate limit errors
- Graceful handling of network errors and timeouts
- Informative messages when API limits are reached

All error messages SHALL suggest specific next steps to resolve the issue.

#### Scenario: Rate limit encountered
- **WHEN** the API returns a 429 (Too Many Requests) status
- **THEN** the server SHALL automatically retry with exponential backoff and notify the user of the delay

#### Scenario: Network error
- **WHEN** a network error or timeout occurs
- **THEN** return a clear error message indicating connectivity issues and suggesting to check internet connection or retry

#### Scenario: Invalid request
- **WHEN** a tool is called with invalid parameters (e.g., negative limit, malformed username)
- **THEN** return a clear error message indicating which parameter is invalid and suggesting correct values

### Requirement: Response Format and Quality
The MCP server SHALL provide high-quality, agent-optimized responses:

- Consistent JSON structure across all tools
- Human-readable Markdown format for direct consumption
- Character limits (default 25,000 tokens) to manage context budget
- Efficient data representation (avoid redundant fields)
- Use of human-readable identifiers over technical codes where possible

#### Scenario: Concise response
- **WHEN** any tool is called with `format="concise"`
- **THEN** return a minimal response with key fields only (e.g., just title and score for posts)

#### Scenario: Detailed response
- **WHEN** any tool is called with `format="detailed"` or without format parameter
- **THEN** return a comprehensive response with all available metadata

#### Scenario: Character limit truncation
- **WHEN** a response would exceed the character limit
- **THEN** truncate the response intelligently (e.g., at comment boundaries) and include a note about truncation
