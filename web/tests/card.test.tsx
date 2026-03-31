import React from "react";
import { render, screen } from "@testing-library/react";

import ContentCard from "@/components/content-card";

it("renders a unified content card", () => {
  render(
    <ContentCard
      title="Scaling laws for agent memory"
      source="arxiv"
      summary="Studies memory tradeoffs for long-running agents."
      tags={["LLM", "Memory"]}
      meta="234 citations"
      timestamp="2h ago"
    />
  );

  expect(screen.getByText("Scaling laws for agent memory")).toBeInTheDocument();
  expect(screen.getByText("Studies memory tradeoffs for long-running agents.")).toBeInTheDocument();
  expect(screen.getByText("LLM")).toBeInTheDocument();
});
