import React from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { vi } from "vitest";

import FilterBar from "@/components/filter-bar";

it("shows linux.do as a selectable source and emits the filter value", async () => {
  const user = userEvent.setup();
  const onChangeSource = vi.fn();

  render(
    <FilterBar
      activeSource="all"
      activeSort="newest"
      activeTheme="signal"
      locale="zh"
      onChangeLocale={() => {}}
      onChangeSort={() => {}}
      onChangeSource={onChangeSource}
      onChangeTheme={() => {}}
      onChangeView={() => {}}
      viewMode="grid"
    />
  );

  await user.click(screen.getByRole("button", { name: "Linux.do" }));

  expect(onChangeSource).toHaveBeenCalledWith("linuxdo");
});

it("shows theme controls and emits the selected theme", async () => {
  const user = userEvent.setup();
  const onChangeTheme = vi.fn();

  render(
    <FilterBar
      activeSource="all"
      activeSort="newest"
      activeTheme="signal"
      locale="zh"
      onChangeLocale={() => {}}
      onChangeSort={() => {}}
      onChangeSource={() => {}}
      onChangeTheme={onChangeTheme}
      onChangeView={() => {}}
      viewMode="grid"
    />
  );

  await user.click(screen.getByRole("button", { name: "主题 深海蓝" }));

  expect(onChangeTheme).toHaveBeenCalledWith("ocean");
});
