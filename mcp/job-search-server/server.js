#!/usr/bin/env node
/**
 * Job Search MCP Server
 *
 * Provides tools to search for jobs across multiple job boards
 * and return structured results for the OpenClaw agent to process.
 *
 * Supported platforms: LinkedIn, Indeed, Google Jobs, JobStreet
 *
 * All searches use HTTP fetch (no Chrome/browser dependency).
 */

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

// ============================================================
// Job Board Scrapers / API Clients
// ============================================================

/**
 * Search LinkedIn Jobs (via public search URL scraping or API)
 * In production, replace with actual LinkedIn API or scraping logic.
 */
async function searchLinkedIn(query, location, options = {}) {
  const params = new URLSearchParams({
    keywords: query,
    location: location || "",
    f_TPR: options.postedWithin || "r604800", // last 7 days
    f_E: options.experienceLevel || "",
    f_WT: options.remoteFilter || "", // 1=onsite, 2=remote, 3=hybrid
    start: String(options.offset || 0),
  });

  const url = `https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?${params}`;

  try {
    const res = await fetch(url, {
      headers: {
        "User-Agent":
          "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
      },
    });

    if (!res.ok) {
      return { platform: "linkedin", jobs: [], error: `HTTP ${res.status}` };
    }

    const html = await res.text();
    const jobs = parseLinkedInHTML(html);
    return { platform: "linkedin", jobs };
  } catch (err) {
    return { platform: "linkedin", jobs: [], error: err.message };
  }
}

/**
 * Parse LinkedIn job listings from HTML response.
 */
function parseLinkedInHTML(html) {
  const jobs = [];
  // Match job card patterns from LinkedIn's guest API
  const cardRegex =
    /<div class="base-card[^"]*"[\s\S]*?<\/div>\s*<\/div>\s*<\/div>/g;
  const titleRegex =
    /<h3[^>]*class="base-search-card__title[^"]*"[^>]*>([\s\S]*?)<\/h3>/;
  const companyRegex =
    /<h4[^>]*class="base-search-card__subtitle[^"]*"[^>]*>([\s\S]*?)<\/h4>/;
  const locationRegex =
    /<span[^>]*class="job-search-card__location[^"]*"[^>]*>([\s\S]*?)<\/span>/;
  const linkRegex = /<a[^>]*href="(https:\/\/www\.linkedin\.com\/jobs\/view\/[^"]*)"[^>]*>/;

  let match;
  while ((match = cardRegex.exec(html)) !== null) {
    const card = match[0];
    const title = titleRegex.exec(card)?.[1]?.trim();
    const company = companyRegex.exec(card)?.[1]?.trim();
    const location = locationRegex.exec(card)?.[1]?.trim();
    const link = linkRegex.exec(card)?.[1];

    if (title) {
      jobs.push({
        title,
        company: company || "Unknown",
        location: location || "Unknown",
        url: link || "",
        platform: "linkedin",
      });
    }
  }

  return jobs;
}

/**
 * Search Indeed Jobs
 */
async function searchIndeed(query, location, options = {}) {
  const params = new URLSearchParams({
    q: query,
    l: location || "",
    sort: "date",
    fromage: options.daysAgo || "7",
    start: String(options.offset || 0),
  });

  const url = `https://www.indeed.com/jobs?${params}`;

  try {
    const res = await fetch(url, {
      headers: {
        "User-Agent":
          "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
      },
    });

    if (!res.ok) {
      return { platform: "indeed", jobs: [], error: `HTTP ${res.status}` };
    }

    const html = await res.text();
    // In production, parse Indeed HTML for job listings
    return {
      platform: "indeed",
      jobs: [],
      note: "Indeed search executed - parse HTML for results",
      rawLength: html.length,
    };
  } catch (err) {
    return { platform: "indeed", jobs: [], error: err.message };
  }
}

/**
 * Search using Google Jobs (via SerpAPI or direct)
 */
async function searchGoogleJobs(query, location, options = {}) {
  const serpApiKey = process.env.SERPAPI_KEY;

  if (!serpApiKey) {
    return {
      platform: "google_jobs",
      jobs: [],
      error: "SERPAPI_KEY not configured. Set it in openclaw.json env.",
    };
  }

  const params = new URLSearchParams({
    engine: "google_jobs",
    q: `${query} ${location || ""}`.trim(),
    api_key: serpApiKey,
    chips: options.remoteOnly ? "date_posted:week,city:remote" : "date_posted:week",
  });

  try {
    const res = await fetch(
      `https://serpapi.com/search.json?${params}`
    );

    if (!res.ok) {
      return { platform: "google_jobs", jobs: [], error: `HTTP ${res.status}` };
    }

    const data = await res.json();
    const jobs = (data.jobs_results || []).map((job) => ({
      title: job.title,
      company: job.company_name,
      location: job.location,
      description: job.description?.substring(0, 300),
      url: job.related_links?.[0]?.link || "",
      platform: "google_jobs",
      extras: {
        posted: job.detected_extensions?.posted_at,
        salary: job.detected_extensions?.salary,
        type: job.detected_extensions?.schedule_type,
      },
    }));

    return { platform: "google_jobs", jobs };
  } catch (err) {
    return { platform: "google_jobs", jobs: [], error: err.message };
  }
}

/**
 * Search JobStreet Jobs (Malaysia, Singapore, Indonesia, Philippines, Hong Kong)
 * Uses JobStreet's public search page - no browser needed.
 */
async function searchJobStreet(query, location, options = {}) {
  // Map common country names to JobStreet country codes
  const countryMap = {
    malaysia: "my",
    singapore: "sg",
    indonesia: "id",
    philippines: "ph",
    "hong kong": "hk",
  };

  // Determine country from location
  let country = "my"; // default Malaysia
  if (location) {
    const loc = location.toLowerCase();
    for (const [name, code] of Object.entries(countryMap)) {
      if (loc.includes(name)) {
        country = code;
        break;
      }
    }
  }

  // JobStreet uses different URL patterns per region
  const baseUrls = {
    my: "https://www.jobstreet.com.my",
    sg: "https://www.jobstreet.com.sg",
    id: "https://www.jobstreet.co.id",
    ph: "https://www.jobstreet.com.ph",
    hk: "https://hk.jobstreet.com",
  };

  const baseUrl = baseUrls[country] || baseUrls.my;
  const params = new URLSearchParams({
    q: query,
    l: location || "",
    sort: "createdAt",
  });

  if (options.daysAgo) {
    params.set("createdAt", `${options.daysAgo}d`);
  }

  const url = `${baseUrl}/jobs?${params}`;

  try {
    const res = await fetch(url, {
      headers: {
        "User-Agent":
          "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        Accept: "text/html,application/xhtml+xml",
        "Accept-Language": "en-US,en;q=0.9",
      },
    });

    if (!res.ok) {
      return { platform: "jobstreet", jobs: [], error: `HTTP ${res.status}` };
    }

    const html = await res.text();
    const jobs = parseJobStreetHTML(html, baseUrl);
    return { platform: "jobstreet", jobs, country, search_url: url };
  } catch (err) {
    return { platform: "jobstreet", jobs: [], error: err.message };
  }
}

/**
 * Parse JobStreet search results from HTML.
 * JobStreet uses Next.js with __NEXT_DATA__ JSON blob.
 */
function parseJobStreetHTML(html, baseUrl) {
  const jobs = [];

  // Try to extract __NEXT_DATA__ JSON (JobStreet uses Next.js)
  const nextDataMatch = html.match(
    /<script id="__NEXT_DATA__"[^>]*>([\s\S]*?)<\/script>/
  );

  if (nextDataMatch) {
    try {
      const data = JSON.parse(nextDataMatch[1]);
      const jobList =
        data?.props?.pageProps?.searchResult?.data ||
        data?.props?.pageProps?.data?.jobs?.data ||
        [];

      for (const job of jobList) {
        jobs.push({
          title: job.title || job.jobTitle || "",
          company:
            job.company?.name ||
            job.companyName ||
            job.advertiser?.description ||
            "Unknown",
          location:
            job.location || job.jobLocation?.label || job.locations?.[0] || "",
          salary: job.salary || job.salaryLabel || "",
          url: job.jobUrl
            ? `${baseUrl}${job.jobUrl}`
            : job.id
              ? `${baseUrl}/job/${job.id}`
              : "",
          platform: "jobstreet",
          posted: job.postedAt || job.listingDate || "",
        });
      }
    } catch (e) {
      // Fall through to regex parsing
    }
  }

  // Fallback: regex-based extraction from HTML
  if (jobs.length === 0) {
    const titleRegex =
      /<h3[^>]*data-search-sol-meta[^>]*>([\s\S]*?)<\/h3>/gi;
    const linkRegex =
      /<a[^>]*href="(\/job\/[^"]*)"[^>]*>/gi;

    // Extract job links
    const links = [];
    let linkMatch;
    while ((linkMatch = linkRegex.exec(html)) !== null) {
      links.push(baseUrl + linkMatch[1]);
    }

    let titleMatch;
    let i = 0;
    while ((titleMatch = titleRegex.exec(html)) !== null) {
      const title = titleMatch[1].replace(/<[^>]+>/g, "").trim();
      if (title) {
        jobs.push({
          title,
          company: "See details",
          location: "",
          url: links[i] || "",
          platform: "jobstreet",
        });
        i++;
      }
    }
  }

  return jobs;
}

// ============================================================
// MCP Server Setup
// ============================================================

const server = new McpServer({
  name: "job-search",
  version: "1.0.0",
});

// --- Tool: search_jobs ---
server.tool(
  "search_jobs",
  "Search for job listings across multiple job boards (LinkedIn, Indeed, Google Jobs, JobStreet)",
  {
    query: z.string().describe("Job title or keywords, e.g. 'Senior Frontend Engineer'"),
    location: z
      .string()
      .optional()
      .describe("Location, e.g. 'San Francisco, CA', 'Remote', 'Malaysia', 'Singapore'"),
    platforms: z
      .array(z.enum(["linkedin", "indeed", "google_jobs", "jobstreet"]))
      .optional()
      .describe("Platforms to search (default: all). Use 'jobstreet' for Southeast Asia jobs."),
    remote_only: z
      .boolean()
      .optional()
      .describe("Filter for remote positions only"),
    days_ago: z
      .number()
      .optional()
      .describe("Only show jobs posted within N days (default: 7)"),
    max_results: z
      .number()
      .optional()
      .describe("Maximum results per platform (default: 10)"),
  },
  async ({ query, location, platforms, remote_only, days_ago, max_results }) => {
    const selectedPlatforms = platforms || ["linkedin", "indeed", "google_jobs", "jobstreet"];
    const options = {
      remoteOnly: remote_only,
      daysAgo: String(days_ago || 7),
      postedWithin: `r${(days_ago || 7) * 86400}`,
      remoteFilter: remote_only ? "2" : "",
    };

    const searches = [];

    if (selectedPlatforms.includes("linkedin")) {
      searches.push(searchLinkedIn(query, location, options));
    }
    if (selectedPlatforms.includes("indeed")) {
      searches.push(searchIndeed(query, location, options));
    }
    if (selectedPlatforms.includes("google_jobs")) {
      searches.push(searchGoogleJobs(query, location, options));
    }
    if (selectedPlatforms.includes("jobstreet")) {
      searches.push(searchJobStreet(query, location, options));
    }

    const results = await Promise.all(searches);

    // Limit results per platform
    const limit = max_results || 10;
    for (const r of results) {
      r.jobs = r.jobs.slice(0, limit);
    }

    const totalJobs = results.reduce((sum, r) => sum + r.jobs.length, 0);

    return {
      content: [
        {
          type: "text",
          text: JSON.stringify(
            {
              query,
              location: location || "Any",
              total_results: totalJobs,
              platforms: results,
            },
            null,
            2
          ),
        },
      ],
    };
  }
);

// --- Tool: get_job_details ---
server.tool(
  "get_job_details",
  "Get detailed information about a specific job listing by URL",
  {
    url: z.string().url().describe("The job listing URL to fetch details from"),
  },
  async ({ url }) => {
    try {
      const res = await fetch(url, {
        headers: {
          "User-Agent":
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        },
      });

      if (!res.ok) {
        return {
          content: [
            { type: "text", text: JSON.stringify({ error: `HTTP ${res.status}` }) },
          ],
        };
      }

      const html = await res.text();

      // Extract text content (strip HTML tags for a rough extraction)
      const textContent = html
        .replace(/<script[\s\S]*?<\/script>/gi, "")
        .replace(/<style[\s\S]*?<\/style>/gi, "")
        .replace(/<[^>]+>/g, " ")
        .replace(/\s+/g, " ")
        .trim()
        .substring(0, 5000);

      return {
        content: [
          {
            type: "text",
            text: JSON.stringify({
              url,
              content_length: textContent.length,
              text_preview: textContent,
            }),
          },
        ],
      };
    } catch (err) {
      return {
        content: [
          { type: "text", text: JSON.stringify({ error: err.message }) },
        ],
      };
    }
  }
);

// --- Tool: search_salary ---
server.tool(
  "search_salary",
  "Get salary range information for a job title and location",
  {
    job_title: z.string().describe("Job title, e.g. 'Software Engineer'"),
    location: z.string().optional().describe("Location for salary data"),
  },
  async ({ job_title, location }) => {
    // In production, integrate with salary APIs (Glassdoor, Levels.fyi, etc.)
    return {
      content: [
        {
          type: "text",
          text: JSON.stringify({
            job_title,
            location: location || "US Average",
            note: "Integrate with Levels.fyi or Glassdoor API for real salary data",
            suggestion:
              "Use Google Jobs salary data from search_jobs results for now",
          }),
        },
      ],
    };
  }
);

// ============================================================
// Start Server
// ============================================================

async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("Job Search MCP Server running on stdio");
}

main().catch((err) => {
  console.error("Failed to start server:", err);
  process.exit(1);
});
