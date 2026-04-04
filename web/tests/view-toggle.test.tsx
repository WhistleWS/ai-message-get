import React from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import ViewToggle from "@/components/view-toggle";

it("toggles between grid and list views", async () => {
  const user = userEvent.setup();
  let value: "grid" | "list" = "grid";

  const { rerender } = render(
    <ViewToggle
      labels={{ grid: "网格", list: "列表" }}
      value={value}
      onChange={(next) => {
        value = next;
        rerender(<ViewToggle labels={{ grid: "网格", list: "列表" }} value={value} onChange={() => {}} />);
      }}
    />
  );

  await user.click(screen.getByRole("button", { name: "网格" }));

  expect(screen.getByRole("button", { name: "列表" })).toBeInTheDocument();
});
