const VALID = {
  channel: new Set(["marketplace", "direct"]),
  issue: new Set(["changed-mind", "damaged", "wrong-item"]),
  response: new Set(["not-contacted", "responded", "unresponsive"]),
};

function requireOption(group, value) {
  if (!VALID[group].has(value)) throw new RangeError(`Unsupported ${group}: ${value}`);
}

export function routeReturn({ channel, issue, days, response }) {
  requireOption("channel", channel);
  requireOption("issue", issue);
  requireOption("response", response);
  if (!Number.isInteger(days) || days < 0) throw new RangeError("Days must be a non-negative integer");

  const marketplace = channel === "marketplace";
  const productIssue = issue !== "changed-mind";
  const withinDemoWindow = days <= 30;
  const evidence = ["Order confirmation", "Current item condition"];
  if (productIssue) evidence.push("Photos of packaging and item", "Short description of the mismatch");

  const path = ["Purchase recorded"];
  let owner;
  let action;
  let status;

  if (!withinDemoWindow) {
    status = "Manual review";
    owner = marketplace ? "Platform support" : "Retailer support";
    action = "Request an exception review; the demonstration window has passed.";
    path.push("Window check", "Exception review");
  } else if (marketplace && response === "unresponsive") {
    status = "Escalate";
    owner = "Marketplace platform";
    action = "Open a platform case and attach the seller contact record.";
    evidence.push("Seller contact attempt");
    path.push("Seller contacted", "No response", "Platform case");
  } else if (response === "responded") {
    status = productIssue ? "Seller review" : "Return setup";
    owner = marketplace ? "Marketplace seller" : "Retailer support";
    action = productIssue ? "Share the evidence packet and request the proposed resolution." : "Confirm the return method and any demonstration conditions.";
    path.push(marketplace ? "Seller contacted" : "Retailer contacted", status);
  } else {
    status = "Contact seller";
    owner = marketplace ? "Marketplace seller" : "Retailer support";
    action = productIssue ? "Send one message with the issue and complete evidence packet." : "Ask for the available return method under the demonstration policy.";
    path.push("Prepare request", owner);
  }

  return {
    status,
    owner,
    action,
    evidence,
    path,
    facts: {
      channel: marketplace ? "Third-party marketplace" : "Direct retailer",
      issue: { "changed-mind": "Changed mind", damaged: "Arrived damaged", "wrong-item": "Wrong item" }[issue],
      timing: `${days} day${days === 1 ? "" : "s"} since delivery`,
      response: { "not-contacted": "Not contacted", responded: "Responded", unresponsive: "No response" }[response],
    },
  };
}
